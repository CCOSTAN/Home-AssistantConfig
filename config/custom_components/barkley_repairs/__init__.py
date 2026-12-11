"""Present private Marketplace risk decisions in the administrator's Repairs screen."""

import asyncio
from datetime import timedelta
from html import escape
import logging
import re

import aiohttp
import voluptuous as vol
from yarl import URL

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started

DOMAIN = "barkley_repairs"
_LOGGER = logging.getLogger(__name__)
CONFIG_SCHEMA = vol.Schema(
    {DOMAIN: vol.Schema({vol.Required("report_url"): cv.url})}, extra=vol.ALLOW_EXTRA
)
_SLOT = {vol.Required("repo"): str, vol.Required("role"): vol.In(["installed", "offered"])}
_SNAPSHOT = vol.Schema({
    vol.Required("issues"): [{
        **_SLOT, vol.Required("riskId"): vol.Match(r"^[0-9a-f]{64}$"),
        vol.Required("ref"): str, vol.Required("urgent"): bool,
        vol.Required("threat"): str, vol.Required("exposure"): str,
        vol.Required("reasons"): [str],
    }],
    vol.Required("pending"): [_SLOT],
})


def _plain_markdown(value):
    """Keep scan evidence as text inside the frontend's Markdown description."""
    return re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", escape(" ".join(value.split()), quote=False))


class BarkleyRepairs:
    def __init__(self, hass, report_url):
        self.hass = hass
        self.report_url = report_url
        self.origin = URL(report_url).origin()
        self.session = async_get_clientsession(hass)
        self.lock = asyncio.Lock()
        self.unavailable = False

    async def refresh(self, _=None):
        if self.lock.locked():
            return
        async with self.lock:
            try:
                async with self.session.get(
                    self.origin / "api/admin/marketplace-repairs",
                    timeout=aiohttp.ClientTimeout(total=10), allow_redirects=False,
                ) as response:
                    response.raise_for_status()
                    snapshot = _SNAPSHOT(await response.json())
            except (aiohttp.ClientError, TimeoutError, ValueError, vol.Invalid):
                if not self.unavailable:
                    _LOGGER.warning("Marketplace review unavailable; retaining existing Repairs")
                self.unavailable = True
                return
            self.unavailable = False
            self.reconcile(snapshot)

    def reconcile(self, snapshot):
        registry = ir.async_get(self.hass)
        current = set()
        pending = {(row["repo"], row["role"]) for row in snapshot["pending"]}
        for row in snapshot["issues"]:
            issue_id = "risk_" + row["riskId"]
            current.add(issue_id)
            placeholders = {
                key: _plain_markdown(row[key]) for key in ("repo", "role", "threat", "exposure")
            }
            placeholders.update(
                name=row["repo"].split("/")[-1], ref=row["ref"],
                reasons="\n".join("- " + _plain_markdown(reason) for reason in row["reasons"]),
            )
            ir.async_create_issue(
                self.hass, DOMAIN, issue_id, is_fixable=True, is_persistent=True,
                severity=ir.IssueSeverity.CRITICAL if row["urgent"] else ir.IssueSeverity.WARNING,
                translation_key="marketplace_risk", translation_placeholders=placeholders,
                data={"repo": row["repo"], "role": row["role"]}, learn_more_url=self.report_url,
            )
        for (domain, issue_id), entry in list(registry.issues.items()):
            if domain == DOMAIN and issue_id.startswith("risk_") and issue_id not in current:
                data = entry.data or {}
                if (data.get("repo"), data.get("role")) not in pending:
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id)

    async def accept(self, issue_id):
        if not re.fullmatch(r"risk_[0-9a-f]{64}", issue_id):
            return "risk_changed"
        async with self.lock:
            try:
                async with self.session.post(
                    self.origin / "api/admin/actions/marketplace-risk",
                    json={"riskId": issue_id.removeprefix("risk_"), "action": "accept"},
                    timeout=aiohttp.ClientTimeout(total=10), allow_redirects=False,
                ) as response:
                    if response.status == 409:
                        return "risk_changed"
                    response.raise_for_status()
                    receipt = await response.json()
                    if response.status == 200 and isinstance(receipt, dict) and receipt.get("ok") is True:
                        return None
            except (aiohttp.ClientError, TimeoutError, ValueError):
                pass
            return "unavailable"


async def async_setup(hass: HomeAssistant, config):
    bridge = BarkleyRepairs(hass, config[DOMAIN]["report_url"])
    hass.data[DOMAIN] = bridge
    async_at_started(hass, bridge.refresh)
    async_track_time_interval(hass, bridge.refresh, timedelta(minutes=1))
    return True
