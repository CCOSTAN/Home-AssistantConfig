"""Build importable Kiosk Satellite dashboards and their shared card plugin."""

import argparse
import copy
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEASONAL = ROOT.parents[1] / "www/kiosk/seasonal"


def shopping_dashboard(entity):
    # A separate popup host scales the touch targets and text together. Enlarging
    # text alone clips the count in the native To-do card's fixed-height header.
    card = {
        "type": "todo", "entity": entity, "title": "Still to buy",
        "layout": "chips", "items": 30, "text_scale": 122, "show_background": False,
        "show_completed": False, "show_due": False, "add_button": False, "confirm": False,
        "tap_action": {"action": "none"}, "grid_options": {"columns": 12, "rows": "auto"},
    }
    popup = {
        "type": "popup", "hash": "shopping", "name": "Shopping list", "icon": "mdi:cart-outline",
        "position": "center", "width": "95%", "max_height": "95%", "radius": 22,
        "background_color": "#0a2034ac", "backdrop": {"dim": 0.18, "blur": 4},
        "auto_close": 75000, "close_button": True, "cards": [card],
    }
    # Opening the catalog entry directly also shows the list.
    view = {"title": "Kitchen List", "path": "home", "max_columns": 1, "ui_scale": 170, "text_scale": 145,
            "sections": [{"cards": [dict(card, title="Shopping list"), popup]}]}
    return {"format": "kiosk-satellite-dashboard", "version": 1, "app": "2026.12.36", "entities": True,
            "plugins": [], "dashboard": {"schema": 1, "title": "Kitchen List", "views": [view]}}


def dashboard(room):
    doc = json.loads((ROOT / "home-layout.json").read_text(encoding="utf-8"))
    kitchen = room == "kitchen"
    title = {"kitchen": "Kitchen", "front-office": "Front Office", "office-rack": "Office Rack"}[room]
    doc["dashboard"]["title"] = title
    view = doc["dashboard"]["views"][0]
    view["title"] = title
    home, photo = view["sections"]
    clock, notice, lawn, driveway = home["cards"]
    notice["room"] = room
    if room != "office-rack":
        notice["entity"] = "sensor.show_household_native_feed"
    if kitchen:
        view["margins"] = {"top": 3, "bottom": 3, "left": 36, "right": 36}
        clock.update(large=True, grid_options={"columns": 5, "rows": 3})
        forecast = {"type": "plugin:office-kiosk-cards/hourly", "entity": "sensor.kitchen_kiosk_hourly_forecast",
                    "grid_options": {"columns": 7, "rows": 3}}
        for camera in (lawn, driveway):
            camera.update(aspect_ratio="21:9", grid_options={"columns": 6, "rows": 3})
        notice.update(large=True, grid_options={"columns": 12, "rows": 3})
        home["cards"] = [clock, forecast, lawn, driveway, notice]
        photo["cards"][-1]["grid_options"]["rows"] = 8

    def section(states, cards):
        return {"type": "grid", "visibility": [{"condition": "state",
                "entity": "sensor.kiosk_native_detail_surface", "state": states}], "cards": cards}

    def card(kind, rows, **options):
        return {"type": kind, "grid_options": {"columns": 12, "rows": rows}, **options}

    def valve_button(label, action, data, entity, state):
        return {"type": "button", "name": label, "icon": "mdi:valve", "show_icon": False,
                "tap_action": {"action": "perform-action", "perform_action": action, "data": data},
                "visibility": [{"condition": "state", "entity": entity, "state": state}],
                "grid_options": {"columns": 12, "rows": 1}}

    prefix = "plugin:office-kiosk-cards/"
    radar = [card(prefix + "detail-header", 1, radar=True), card(prefix + "radar", 6)]
    if kitchen:
        radar[1]["grid_options"] = {"columns": 8, "rows": 5}
        radar.extend([{"type": prefix + "radar-summary",
                       "entity": "sensor.pirateweather_minutely_summary",
                       "grid_options": {"columns": 4, "rows": 5}}, notice])
    def visible_on(item, states):
        item["visibility"] = [{"condition": "state", "entity": "sensor.kiosk_native_detail_surface", "state": states}]
        return item

    detail = []
    categories = [
        ("weather", "NWS weather alert", "mdi:weather-lightning-rainy", "#ffc782"),
        ("entry_points", "Doors and windows", "mdi:door-open", "#ffc782"),
        (["phyn", "phyn_confirm"], "Water system", "mdi:water", "#89d9ed"),
        ("hot_water", "Hot water", "mdi:water-boiler", "#ffb592"),
    ]
    for states, title, icon, accent in categories:
        detail.append(visible_on(card(prefix + "detail-header", 1, title=title, icon=icon, accent=accent), states))

    readings = [
        ("hot_water", "Available", "sensor.rheem_wh_available_hot_water", "", "%", "mdi:water-percent", "#ffb592"),
        ("hot_water", "Target", "water_heater.rheem_wh", "temperature", "°F", "mdi:thermometer", "#ffb592"),
        ("phyn", "Water flow", "sensor.phyn_average_water_flow_rate", "", "gal/min", "mdi:water", "#89d9ed"),
        ("phyn", "Pressure", "sensor.phyn_current_water_pressure", "", "psi", "mdi:gauge", "#89d9ed"),
    ]
    for state, label, entity, attribute, unit, icon, accent in readings:
        tile = card(prefix + "reading", 2, label=label, entity=entity, attribute=attribute,
                    unit=unit, icon=icon, accent=accent)
        tile["grid_options"]["columns"] = 6
        detail.append(visible_on(tile, state))

    detail.append({"type": "markdown", "content": (ROOT / "alert-detail.jinja").read_text(encoding="utf-8"),
                   "grid_options": {"columns": 12, "rows": "auto"}})
    selector = "input_text.kitchen_kiosk_detail_view"
    pending = valve_button("Review turning water on", "input_text.set_value",
                           {"entity_id": selector, "value": "phyn_confirm"}, selector, "phyn")
    confirm = valve_button("Hold to confirm water is safe to restore", "script.kitchen_kiosk_restore_phyn_water",
                           {}, selector, "phyn_confirm")
    confirm["hold_action"] = confirm.pop("tap_action")
    confirm["tap_action"] = {"action": "none"}
    for control in (pending, confirm):
        control["visibility"].append({"condition": "state", "entity": "valve.phyn_shutoff_valve", "state": "closed"})
    view["sections"].extend([section("radar", radar),
        section(["weather", "phyn", "phyn_confirm", "entry_points", "hot_water"], detail + [pending, confirm])])
    selected = "input_text." + room.replace("-", "_") + "_native_notice"
    idle = ["none", "unknown", "unavailable", ""]
    no_selection = {"condition": "state", "entity": selected, "state": idle}
    home["visibility"].append(no_selection)
    radar_section = view["sections"][2]
    radar_section["visibility"].append(no_selection)
    notice_section = section(["home", "radar"], [
        {"type": "button", "name": "Close notice", "icon": "mdi:close", "show_icon": False,
         "tap_action": {"action": "perform-action", "perform_action": "input_text.set_value",
                        "data": {"entity_id": selected, "value": "none"}},
         "grid_options": {"columns": 12, "rows": 1}},
        {"type": "markdown", "grid_options": {"columns": 12, "rows": "auto"},
         "content": (ROOT / "notice-detail.jinja").read_text(encoding="utf-8")
             .replace("NOTICE_SELECTOR", selected).replace("NOTICE_FEED", notice["entity"])}
    ])
    notice_section["visibility"].append({"condition": "state", "entity": selected, "state_not": idle})
    view["sections"].append(notice_section)
    return doc


def seasonal_art(slot, seasons):
    season = "entity.attributes.season"
    # Literal sources let Kiosk Satellite register the bundled images at install.
    return {
        "type": "stack", "width": slot["width"], "height": slot["height"],
        "visible": f"=contains({json.dumps(seasons)}, {season})",
        "children": [{**slot, "src": f"asset:seasons/{name}.png",
                      "visible": f"={season} == '{name}'"} for name in seasons],
    }


def music_layout(notice, music, seasons):
    playing = ("state('sensor.living_room_nest_now_playing') == 'playing' && "
               "attr('sensor.kiosk_household_alert','urgent') == false && "
               "state('sensor.kiosk_active_camera_view') == 'none' && "
               "state('sensor.kiosk_native_detail_surface') == 'home' && "
               "state('input_boolean.guest_mode') == 'off'")
    slides = notice["child"]["children"]
    row = slides[1]["template"]["children"]
    artwork = row[-1]
    row[-1] = seasonal_art(artwork, seasons)

    kitchen = copy.deepcopy(notice)
    _, kitchen_notice, _, crossing, peek = kitchen["child"]["children"]
    # Keep holiday-day animations inside the notice while the music card is beside it.
    crossing["children"][0]["width"] = crossing["children"][0]["width"].replace("* 185", "* 98")
    peek.update(width=138, height=95)
    stripe, text, kitchen_art = kitchen_notice["template"]["children"]
    # Reserve the artwork's space while the larger character peeks in.
    kitchen_art["opacity"] = f"=({peek['visible'][1:]}) ? 0 : 1"
    stripe["height"] = 102
    header, title, detail = text["children"]
    header["children"][1]["size"] = 21
    title.update(size=34, max_lines=2)
    detail.update(size=22, max_lines=2)

    # On a Show 5, advance the notice index only after a complete notice/music pair.
    # Both the displayed notice and its tap target must select the same item.
    compact = copy.deepcopy(notice)
    slot = "(floor(now.ms / 60000) * 6 + floor(now.second / 10))"
    notice_slot = "floor(" + slot + " / 2)"
    repeat = compact["child"]["children"][1]
    repeat["template"]["children"].pop()  # The seasonal artwork sits below the pinned cover.
    item = "entity.attributes.items[" + notice_slot + " % len(entity.attributes.items)]"
    repeat["items"] = "=[" + item + "]"
    compact["tap"]["data"]["notice_id"] = "=" + item + ".notice_id"
    phase = "=" + slot + " % 2 == "
    cover, track_text = music["child"]["children"]
    compact_art = seasonal_art({**artwork, "width": 98, "height": 54}, seasons)
    cover_size = compact_art["visible"] + " ? 85 : 115"
    compact_cover = {**cover, "width": cover_size, "height": cover_size}
    alternating_text = {"type": "stack", "flex": 1, "children": [
        {**compact, "visible": phase + "0"},
        {**music, "child": track_text, "visible": phase + "1"},
    ]}

    return {"type": "stack", "shell": False, "children": [
        {**notice, "visible": "=!(" + playing + ")"},
        {"type": "row", "fill": True, "align": "stretch", "gap": 3,
         "visible": "=config.large && " + playing,
         "children": [{**kitchen, "flex": 3}, {**music, "flex": 2}]},
        {"type": "row", "align": "stretch", "fill": True, "gap": 4,
         "visible": "=!config.large && " + playing,
         "children": [alternating_text, {
             "type": "box", "align": "top-right", "padding": [3, 2],
             "child": {"type": "column", "gap": 3, "children": [compact_cover, compact_art]},
         }]},
    ]}


def build(out, shopping_list="todo.shopping_list"):
    out.mkdir(parents=True, exist_ok=True)
    imports = {room: dashboard(room) for room in ("office-rack", "front-office", "kitchen")}
    imports["kitchen-list"] = shopping_dashboard(shopping_list)
    for slug, doc in imports.items():
        (out / f"{slug}.ksdashboard.json").write_text(
            json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    source = ROOT / "office-cards"
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(
            out / "office-kiosk-cards.zip", "w", zipfile.ZIP_DEFLATED) as plugin:
        art = sorted(svg for svg in SEASONAL.glob("*.svg") if not svg.stem.endswith("-emblem"))
        for path in sorted(source.rglob("*")):
            if path.is_file():
                if path.name == "notice.json":
                    notice = json.loads(path.read_text(encoding="utf-8"))
                    music = json.loads((path.parent / "now-playing.json").read_text(encoding="utf-8"))
                    plugin.writestr(path.relative_to(source).as_posix(),
                                    json.dumps(music_layout(notice, music, [svg.stem for svg in art])))
                else:
                    plugin.write(path, path.relative_to(source))
        # Android's native image decoder needs raster versions of the same HA artwork.
        for svg in art:
            png = Path(work) / (svg.stem + ".png")
            subprocess.run(["magick", "-background", "none", "-density", "144",
                            str(svg), "-resize", "210x120", str(png)], check=True)
            plugin.write(png, "assets/seasons/" + png.name)
        for name in ("LICENSE-GRAPHICS.txt", "sources.json"):
            plugin.write(SEASONAL / name, "assets/seasons/" + name)
    version = json.loads((source / "kiosk-satellite-plugin.json").read_text(encoding="utf-8"))["version"]
    with zipfile.ZipFile(out / f"show-dashboards-{version}.zip", "w", zipfile.ZIP_DEFLATED) as release:
        release.write(ROOT / "README.md", "README.md")
        release.write(out / "office-kiosk-cards.zip", "office-kiosk-cards.zip")
        for slug in imports:
            release.write(out / f"{slug}.ksdashboard.json", f"{slug}.ksdashboard.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--shopping-list", default="todo.shopping_list",
                        help="Kitchen to-do entity matching the kitchen_kiosk_shopping_list secret")
    args = parser.parse_args()
    build(args.output, args.shopping_list)
