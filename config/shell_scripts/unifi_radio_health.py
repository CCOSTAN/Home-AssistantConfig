#!/usr/bin/env python3
"""Read completed UniFi radio statistics locally for the Systems dashboard."""

from http.cookies import SimpleCookie
import json
from pathlib import Path
import time

import urllib3
import yaml


CONFIG = Path("/config")
WINDOW = 300_000
RADIOS = {"wifi0": "2.4 GHz", "wifi1": "5 GHz"}
METRICS = ("wifi_tx_attempts", "num_sta_avg", "rx_bytes", "tx_bytes")


def inspect_radios(devices, rows, end):
    """End is the exclusive UTC boundary of the last complete five-minute bin."""
    issues = []
    bins = {(row["ap"], row["time"]): row for row in rows}
    if not devices:
        return ["No access point telemetry"]
    for device in devices:
        if device.get("state") != 1:
            continue  # Offline APs are outside this radio-level check.
        name = device["name"]
        slots = [bins.get((device["mac"], end - i * WINDOW)) for i in (2, 1)]
        if not all(slots):
            issues.append(f"{name} statistics incomplete")
            continue
        for radio, band in RADIOS.items():
            samples = [tuple(row.get(f"{radio}-{key}") for key in METRICS) for row in slots]
            if any(value is None or value < 0 for sample in samples for value in sample):
                issues.append(f"{name} {band} statistics incomplete")
            elif all(clients >= 3 and attempts < 100 and rx + tx < 500_000
                     for attempts, clients, rx, tx in samples):
                issues.append(f"{name} {band} traffic nearly stopped for 10 minutes")
    return sorted(issues)


def read_controller(inspect):
    """Run one local, read-only inspection without exporting session credentials."""
    # The controller shares the host. Always use loopback and verify its managed
    # TLS name against the CA store, including after certificate rotation.
    tls_name = (CONFIG / "secrets/unifi_tls_name").read_text().strip()
    with (CONFIG / "secrets.yaml").open() as source:
        login = yaml.safe_load("".join(line for line in source
                                      if line.startswith(("unifi_username:", "unifi_password:"))))
    headers = {"Content-Type": "application/json"}
    with urllib3.HTTPSConnectionPool("127.0.0.1", 8443, server_hostname=tls_name,
                                     assert_hostname=tls_name, cert_reqs="CERT_REQUIRED",
                                     timeout=5, retries=False) as pool:
        def request(path, data=None):
            response = pool.request("GET" if data is None else "POST", path, headers=headers,
                                    body=json.dumps(data) if data is not None else None,
                                    redirect=False)
            if response.status != 200:
                raise RuntimeError("Controller request failed")
            cookies = SimpleCookie()
            for item in response.headers.getlist("Set-Cookie"):
                cookies.load(item)
            if cookies:
                headers["Cookie"] = "; ".join(v.OutputString(attrs=[]) for v in cookies.values())
            payload = response.json()
            if payload["meta"]["rc"] != "ok":
                raise RuntimeError("Controller report unavailable")
            return payload["data"]

        request("/api/login", {"username": login["unifi_username"],
                               "password": str(login["unifi_password"]), "remember": False})
        try:
            devices = [d for d in request("/api/s/default/stat/device") if d["type"] == "uap"]
            return inspect(devices, request)
        finally:
            pool.request("POST", "/api/logout", headers=headers, redirect=False)


def radio_report(devices, request):
    # Allow 90 seconds for aggregation. Missing slots never count as zero.
    end = int(time.time() - 90) // 300 * WINDOW
    rows = request("/api/s/default/stat/report/5minutes.ap", {
        "start": end - 2 * WINDOW, "end": end - 1,
        "attrs": ["ap", "time"] + [f"{r}-{k}" for r in RADIOS for k in METRICS],
    })
    return inspect_radios(devices, rows, end)


def collect():
    return read_controller(radio_report)


if __name__ == "__main__":
    try:
        issues = collect()
    except Exception:
        # Keep authentication material, device data and response bodies private.
        issues = ["UniFi radio telemetry unavailable"]
    print(json.dumps({"status": "warning" if issues else "ok", "issues": issues}))
