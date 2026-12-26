"""Project the shared kiosk notice model into a native dashboard sensor."""
import base64
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parents[1]
MODEL = CONFIG_DIR / "www/kiosk/ambient.js"

# QuickJS implements Date in local time but does not ship Intl. These are the
# two US date formats used by the shared browser renderer.
LOCAL_DATES = """
Date.prototype.toLocaleDateString = function() {
    const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    return months[this.getMonth()] + ' ' + this.getDate();
};
Date.prototype.toLocaleTimeString = function() {
    const hour = this.getHours();
    return (hour % 12 || 12) + ':' + String(this.getMinutes()).padStart(2,'0') +
        (hour < 12 ? ' AM' : ' PM');
};
"""

def utility_notice(states):
    def state(entity):
        return states.get(entity, {}).get("state")

    if state("binary_sensor.powerwall_grid_status") != "off":
        return None
    policy = states.get("sensor.power_resilience_recommended_stage", {})
    attrs = policy.get("attributes", {})
    anchor = state("input_datetime.power_resilience_outage_started")
    title = "Power out, start time unknown"
    if anchor and anchor == attrs.get("outage_started_at"):
        try:
            start = datetime.fromisoformat(anchor)
            prefix = "" if start.date() == datetime.now().date() else start.strftime("%b %d ")
            title = "Power out since " + prefix + start.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            pass
    try:
        charge = float(state("sensor.powerwall_charge"))
    except (TypeError, ValueError):
        charge = -1
    battery = f"Powerwall {int(charge + 0.5)}%" if 0 <= charge <= 100 else "Charge unavailable"
    advice = {"OBSERVE": "Monitor battery use.", "SHED_1": "Delay heavy appliance use.",
              "SHED_2": "Turn off nonessential loads.", "PRESERVE": "Use essential devices only."}
    stage = policy.get("state") if attrs.get("grid_status") == "off" else None
    return {"kicker": "UTILITY POWER", "title": title, "icon": "mdi:transmission-tower-off",
            "detail": battery + " · " + advice.get(stage, "Guidance unavailable."), "accent": "#c62828"}


def render(states):
    import quickjs

    context = quickjs.Context()
    context.set_memory_limit(16 * 1024 * 1024)
    context.set_time_limit(1)
    context.eval("var window = {};")
    context.eval(LOCAL_DATES)
    context.eval(MODEL.read_text(encoding="utf8"))
    context.set("snapshot", context.parse_json(json.dumps(states)))
    context.set("utility", context.parse_json(json.dumps(utility_notice(states))))
    result = context.eval("""
        const model = window.BearStoneKioskAmbient;
        const rack = 'Office Show';
        const household = model.build(snapshot, new Date()).items.map(item => {
            // Native dashboards have no recorder-backed geographic map. Keep
            // the actual reported place and its timestamp in the slide.
            if (item.action?.data?.detail_type !== 'family') return item;
            const {action, ...location} = item;
            return {...location, person: action.data.detail_subject};
        });
        const issues = model.withSystemsIssues(household, snapshot, rack, rack);
        const ups = model.compactPowerNotice(snapshot, rack, 'Front Office Show', null, rack);
        const items = model.withPowerNotice(issues, ups);
        const sources = [...new Set([...model.dependencies,
            'binary_sensor.powerwall_grid_status', 'sensor.power_resilience_recommended_stage',
            'input_datetime.power_resilience_outage_started', 'sensor.powerwall_charge',
            'sensor.infra_dashboard_active_issue_count', 'cover.large_garage_door',
            'cover.small_garage_door', ...['office_ups_eaton_550', 'office_ups_cyberpower',
            'garage_ups'].flatMap(name => ['status_data','battery_runtime'].map(s => 'sensor.' + name + '_' + s))
        ])].filter(id => !id.startsWith('camera.'));
        const seasonal = model.seasonal(snapshot);
        JSON.stringify({status: snapshot['sensor.infra_dashboard_active_issue_count'] ? 'ready' : 'loading',
            sources, items, household: model.withPowerNotice(household, utility),
            season: seasonal.mode, palette: seasonal.native || {}});
    """)
    feed = json.loads(result)
    for slide in feed["items"] + feed["household"]:
        # Identify the displayed notice across rotation and polling. Repeated
        # copies of the same slide intentionally resolve to the same notice.
        identity = [slide.get("moreInfo") or slide.get("kicker"), slide["title"],
                    slide.get("action"), slide.get("person")]
        if slide["kicker"].startswith(("PHONE NOTIFICATION", "NEW PERSONAL BEST", "ON FOOT - ")):
            identity.append(slide["detail"])
        slide["notice_id"] = "n_" + hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:24]
        accent = slide.get("accent", "").lstrip("#")
        if len(accent) == 6:
            # Muted source colors suit the light Lovelace banner. Lift them
            # toward white for native icons and the narrow category stripe.
            rgb = bytes.fromhex(accent)
            slide["nativeAccent"] = "#" + "".join(f"{round(c + (255 - c) * 0.44):02x}" for c in rgb)
    return feed


if __name__ == "__main__":
    # The bind-mounted dependency survives Home Assistant container replacement.
    sys.path.insert(0, str(CONFIG_DIR / "deps" / "office-kiosk"))
    snapshot = json.loads(base64.b64decode("".join(sys.argv[1:]), validate=True))
    print(json.dumps(render(snapshot), separators=(",", ":")))
