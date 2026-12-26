<h1 align="center">
  <a name="logo" href="https://www.vCloudInfo.com/tag/iot"><img src="https://raw.githubusercontent.com/CCOSTAN/Home-AssistantConfig/master/x_profile.png" alt="Bear Stone Smart Home" width="200"></a>
  <br>
  Bear Stone Smart Home Documentation
</h1>
<h4 align="center">Be sure to :star: my configuration repo so you can keep up to date on any daily progress!</h4>

<div align="center">

[![X Follow](https://img.shields.io/static/v1?label=talk&message=3k&color=blue&logo=twitter&style=for-the-badge)](https://x.com/ccostan)
[![YouTube Subscribe](https://img.shields.io/badge/VIEW-6.8K-FF0000?logo=Youtube&logoColor=%23DF5D44&style=for-the-badge)](https://www.youtube.com/vCloudInfo?sub_confirmation=1)
[![GitHub Stars](https://img.shields.io/github/stars/CCOSTAN/Home-AssistantConfig.svg?label=STARS&logo=github&style=for-the-badge)](https://github.com/CCOSTAN/Home-AssistantConfig/stargazers) <br>
[![HA Version Badge](https://raw.githubusercontent.com/ccostan/home-assistantconfig/master/ha-version-badge.svg)](https://github.com/CCOSTAN/Home-AssistantConfig/blob/master/config/.HA_VERSION)
[![Last Commit](https://img.shields.io/github/last-commit/CCOSTAN/Home-AssistantConfig/master?style=plastic)](https://github.com/CCOSTAN/Home-AssistantConfig/commits/master)
[![Commit Activity](https://img.shields.io/github/commit-activity/y/CCOSTAN/Home-AssistantConfig.svg?style=plastic)](https://github.com/CCOSTAN/Home-AssistantConfig/commits/master)

</div>

<h1 align="center">
  Dashboards (Lovelace YAML)
</h1>

This folder holds YAML-managed Home Assistant Lovelace dashboards, UI resources, and themes.

### Charging history

The Systems Car view reads the existing JuiceBox long-term statistics. The daily graph and rolling 30-day total use Home Assistant's built-in cards and display kWh.

[![Watch the ApexCharts migration](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/vVjSs97Q-t4) [![Read the ApexCharts guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/replacing-apexcharts-card-home-assistant-dashboards.html)

### Recorder database history

The [Systems database view](infrastructure/partials/mariadb_sections.yaml) shows 90 days of database size and daily state writes, a seven-day moving average, and the ten busiest entities over 30 completed local days. Expand an entity to see its ID, its share of all state rows, and the number of days it appeared in the daily top ten. The native Storage report shows the space used by retained data. Compare both before changing what you record. The [ApexCharts follow-up](https://youtu.be/vVjSs97Q-t4) shows the existing button-card template drawing the daily counts and moving average.

The [MariaDB package](../packages/mariadb.yaml) calls the [snapshot runner](../shell_scripts/mariadb_snapshot.py) and [workload collector](../shell_scripts/recorder_workload.py). The collector needs MariaDB, the existing Recorder database URL, and a writable local cache. Backfill can count only retained rows. The oldest partially retained day and the current day are omitted. [Screenshots and worked example](https://github.com/CCOSTAN/Home-AssistantConfig/issues/2081).

[![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/aSqmCvG_6_8) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/whats-filling-my-home-assistant-recorder-database.html)

The Home and Systems status grids fit their columns to the available card area, including when the sidebar is open. Long names and readings wrap at their usual text size.

Systems > HVAC shows the downstairs cooling plan below equipment maintenance.
The tiles show indoor temperature, the thermostat's reported target and activity, and Guest Mode.
The scheduler supplies the reason and the next time or event that can change the target.
The plan flags pending thermostat changes and explains holds, drying cycles, and door or grid delays.
Expand the schedule details for the humidity reading and operating rules.
The 24-hour timeline shows recorded room temperature, target, and cooling intervals.
The 30-day chart shows daily cooling hours, including today's hours so far.

Home, Mobile, and Systems show optional, unexpired appliance notices in a blue banner above their controls. Informational notices stay outside actionable issue counts and health warnings. The banner reuses existing live telemetry without additional sensors or history.

### Walkthrough
- Mobile quick-access video: [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/ujP-zYLEso8)
- Mobile quick-access companion post: [![vCloudInfo Blog Post](https://img.shields.io/static/v1?label=vCloudInfo&message=Blog%20Post&color=21759B&logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/07/home-assistant-mobile-dashboard-big-buttons.html)
- Video: [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/aFis2YPeSuY)
- Companion post: [![vCloudInfo Blog Post](https://img.shields.io/static/v1?label=vCloudInfo&message=Blog%20Post&color=21759B&logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/02/home-assistant-dashboard-design-system-button-card.html)
- Kiosk camera tablet video: [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/ChgEu0IDWzc)

### Why this exists
- Home Assistant stores dashboards and resources in `config/.storage/` by default (runtime state).
- YAML dashboards make the UI version-controllable and editable by automation tools (including Codex).

### What is in here
- `resources.yaml`
  - Marketplace card modules load from `/local/community/`. Locally maintained card modules load from `/local/`.
  - This is used when `lovelace.resource_mode: yaml` is enabled.
  - Card-mod is also preloaded through `frontend.extra_module_url` so nested kiosk cards receive their styles on cold loads. Keep both card-mod URLs identical and refresh their cache version together when the installed module changes.
- `SCRATCHPAD.md`
  - Parking lot for multi-step dashboard work and patterns.
- `<dashboard>/`
  - One folder per dashboard (example: `overview/`, `infrastructure/`, `kiosk/`).
  - `dashboard.yaml` is the dashboard entrypoint.
  - `views/` contains one YAML file per view.
  - `partials/` is reusable card lists included into views.
  - `popups/` is reusable standalone popup cards (typically `bubble-card`) included into views.
  - `card_mod/` is CSS overrides (use only when card-native options are insufficient).
- `shared/`
  - Cross-dashboard reuse only. If something is only used by one dashboard, keep it in that dashboard folder.

### Camera Timeline Playback

The Frigate Events Card keeps its event gallery and continuous-recording timeline. Its resource loads through `www/frigate-events-navigation.js`, which reuses `www/frigate-events-auth.js` to import the HACS card and sign the timeline manifest and MP4 fallback through Home Assistant. Frigate passes the manifest signature to the recording segments; native video playback also needs a signed URL. The adapters are scoped to this card and preserve the installed HACS bundle and direct Frigate URL behavior.

On Clips, the activity selector includes Doorstep visits and Wildlife. Wildlife filters recorded clips by the configured bear, cat, dog, and mouse labels and can be combined with a camera selection. Labels are Frigate classifications, and available clips depend on retention.
Wildlife omits the individually reviewed Filter Gate foliage false positives listed in its configuration; the underlying Frigate events are retained.

This bridges the unsigned timeline URLs in Frigate Events Card v2.5.23. Recheck playback after card upgrades and remove the adapter when upstream signs both timeline paths. The adapter discards pending authorization when the camera, time window, or modal changes.

The HACS bundle import carries its installed version, and adapter imports are versioned together. Bump the bundle URL and dependent adapter URLs when updating this chain; otherwise a browser can combine the new review controls with a cached older card that has no timeline API.

The Live Cameras view at `live-cameras` keeps its existing camera layout. Tap a camera tile to open its live camera dialog; its compact recorded thumbnails play individual clips. Home's Birdseye tile opens Live Cameras. The full timeline is enabled only on the dedicated Clips view at `clips`. There, clicking a clip opens the timeline at its event time. Now uses a shared clock about 30 seconds behind current time so completed recording segments can be played. Camera switches preserve Now or the current historical playhead, including a clip's event time. Cameras without footage at the selected time show a gap message and keep that time selected.

Camera changes freeze the selected recording time and hide outgoing and initial frames until the incoming stream has sought to that time. Recording timestamps provide the common reference; camera-generated clock overlays can differ.

When saved footage ends, playback holds its last frame unless later recordings are available. It does not open an empty stream just because the current time advanced while the video was playing.

The Clips view shows 60 recorded clips per page with readable camera, object and date/time labels, a camera filter, and Older/Newer navigation. Live Cameras shows only eight thumbnails in two desktop rows, without a heading, filters, paging controls or visible captions. Accessible thumbnail labels still identify each event. Both browsers request saved video clips, including clips without snapshots, rather than snapshot-only detections. Integer API pagination overlaps boundary seconds and excludes seen IDs to avoid dropping fractional-second events. The Clips archive's Recent footage button opens the selected camera near Now; if that time has no recording, it opens the latest saved segment from the past 24 hours and reports its time. With All cameras selected, it uses the newest displayed clip's camera. Camera switches then preserve that selected recording time. Old `camera` and `cameras` bookmarks redirect to `live-cameras` and `clips`, respectively.

All three event cards share the ordered recording-camera list in `overview/partials/frigate_camera_names.yaml`. Add or remove a Frigate camera there to change the available timeline tabs, even when a camera has no recent detections. All nine recording cameras are included; Birdseye is a composite feed and Blink has no Frigate recording history. Camera tabs and transport controls wrap on narrow screens. Availability and recording gaps remain properties of each camera's saved footage.

### Mobile Quick Access
- During a confirmed utility outage, Mobile shows the outage start in home local time, Powerwall charge, and the household recommendation above its controls. The Kitchen and Front Office Shows alternate that message with household notices until grid power returns.
- Mobile is the second visible Overview view, directly after Home and before Live Cameras.
- Two-column controls use large labels, states, icons, and touch targets for quick use without glasses.
- Primary actions cover garage doors, the front-door lock, thermostats, household alerts, and entry-point status.
- Living Room TV lives on Systems > Kiosks, with a branded Raven launch/status card and separate large-button Roku Remote and TV Remote subviews. The main Overview tabs and Mobile page keep TV controls out of the way.
- Packages opens the doorbell camera; Systems opens the desktop control center; destination views place a large Back to Home control at the top.

### Lighting Controls
- **Home** places lighting beneath Sleep Score in the middle column, keeping family presence and cameras directly below the priority ribbon. On Now, Indoor, Exterior, All Lights Off, and the shared everyday controls use two equal columns.
- **Mobile** keeps Lights & Switches and All Lights Off together in its first quick-control row. The lighting submenu has the same shutdown action; native Back returns to the view used to enter it.
- **All Lights Off** calls `script.lighting_all_off`. It targets available household lights and an explicit allowlist of lamp, accent, landscape, and seasonal outlets. Media power, thermostat power, screens, network indicators, and voice routines are outside its scope.
- **On Now** and the shutdown script share `custom_templates/lighting.jinja`, so their lighting membership stays aligned. The switch allowlist rejects equipment switches even if a broad group later includes one.
- Everyday, Indoor, Exterior, and On Now use native tiles. Each light is one Tab stop with its name and current state. Enter, Space, click, or tap toggles it. Press and hold or use Shift+F10 to open its details. Turning a light off from the keyboard in On Now keeps focus at the same list position.
- The shared everyday buttons combine Living Room main lights and accents using the native **Living Room Lighting** Light Group helper (`light.living_room_lighting`, members `light.living_room_lights` and `light.living_room_accents`, any-on state, members visible). The existing Kitchen group already includes Sink. Detailed Indoor controls retain individual light groups.
- Tap a named light or group to toggle it; hold for native brightness, color, and entity details. **OFFLINE** stays visible on unavailable room controls. Bedtime, guest-mode, motion, sunset, and other lighting automations keep their existing behavior.

### Camera Overview

The Camera tab keeps the doorbell and pool on the left, three exterior cameras across the upper right, and Kids Gate, Bedroom Gate, Filter Gate, and Conico Wireless across the second right-hand row. A full-width grid prevents the camera group from wrapping below the doorbell on desktop; narrow screens reflow into two columns. Recent Frigate events remain below the camera rows.

### Event-Driven Kiosk Dashboards
- The Bedroom tablet labels a failed image on the affected camera and clears the warning after its next valid frame. A Home Assistant connection warning appears below the alarm heading.
- The Bedroom tablet shows each person's next wake alarm in large type, alternating every eight seconds. It reads the existing Carlo and Stacey bedroom alarm sensors and shows when an Echo reports no alarm set.
- Upcycled Nest display: [project guide](../../docs/NEST_DISPLAY.md), [round kiosk preview](infrastructure/partials/kiosk_sections.yaml), [Nest Album submenu](infrastructure/views/05za_nest_album.yaml), [![Watch Nest upcycling](https://img.shields.io/badge/Watch-Nest%20Upcycling-FF0000?logo=youtube&logoColor=white)](https://youtu.be/fuS1voqRznY) [![Nest display blog](https://img.shields.io/static/v1?label=vCloudInfo&message=Nest%20Display&color=21759B&logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/10/repurpose-nest-thermostat-home-assistant-display.html)
- Logic and recovery package: [`kiosk_tablet.yaml`](../packages/kiosk_tablet.yaml)
- Bedroom dashboard: [`dashboard.yaml`](bedroom/dashboard.yaml)
- Bedroom landscape view: [`01_home.yaml`](bedroom/views/01_home.yaml)
- Android 5 fixed-dark renderer: [`bedroom-kiosk.html`](../www/bedroom-kiosk.html)
- Kiosk Satellite preview: [`dashboard.yaml`](kiosk_satellite_staging/dashboard.yaml)
- Kitchen tablet view: [`01_home.yaml`](kiosk_satellite_staging/views/01_home.yaml). Verified personal bests rotate for seven days alongside household reminders; the Health view retains step trends without persistent record cards. While the sink light is unavailable, a rotating reminder asks occupants to check its physical switch and clears when the light reconnects.
- All three Echo Shows have a native home. Kitchen shows the next five hourly weather readings above two cameras and a lower household notice band. Front Office has a compact clock and household notices. The rack Office alternates household notices with Systems issues and individual UPS alerts. Kitchen and Front Office alternate confirmed utility outages with household notices. Tap a package notice for the current front-door still and the classifier's last check time. Close dismisses the shared detail timer. Tap the clock or Kitchen forecast for the native Melbourne NOAA radar loop. NWS, entry, Phyn and hot-water details stay native. Family notices display the reported location and time. The Shows omit the geographic trail map.
- Native Echo Show walkthrough and [build instructions](kiosk_satellite_native/README.md). [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/V_PRWiziB6s) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/kiosk-satellite-native-dashboards-echo-show.html)
- Build the shared cards ZIP, three room dashboards and the [Kitchen List import](kiosk_satellite_native/README.md#kitchen-shopping-list) with Python 3 and ImageMagick 7: `python config/dashboards/kiosk_satellite_native/build.py OUTPUT_DIRECTORY`. The builder includes raster versions of the existing seasonal art and its attribution. Install the ZIP on each Show, import its dashboard, limit all sections to the intended kiosk, and choose that room's native start dashboard in Classic navigation, and select the Household native skin for dark, category-accented notifications. Supply the per-device status credentials in the [Home Assistant package](../packages/office_kiosk_native.yaml). For rollback, restore the original room's Lovelace start URL and expected health route. [Fleet issue](https://github.com/CCOSTAN/Home-AssistantConfig/issues/2108)
- The rack Show lists estimated minutes remaining for each UPS running on battery. The office Amazon Basics 800, office CyberPower, and garage UPS share one notice. Each clears when it returns to line power.
- Automatic day/night theme: [`kiosk_satellite.yaml`](themes/kiosk_satellite.yaml)

The displays share only the reusable event and screen-policy state they need. Kitchen keeps its clock/current-weather/forecast banner and rotating household context, including the next confirmed cruise countdown, while the fixed-landscape Bedroom dashboard omits the redundant clock and uses that space for the next wake alarm, security/weather context, larger Front Lawn and Driveway feeds, and a readable household alert. Fresh personal bests rotate on Kitchen and alternate with lower-priority Bedroom context for seven days; safety alerts and reminders retain priority. Both use the same Garage-then-Front-Door event priority, with Garage held for three minutes after both doors close before the default dashboard returns. A lower-priority Frigate Driveway alert replaces both displays with the live Driveway feed until occupancy clears or ten minutes elapse, whichever happens first. The canonical Bedroom Lovelace view and its Android 5 lightweight renderer consume the same camera, header, and alert sensors; the renderer bypasses only the unsupported Home Assistant frontend on the frozen Fire WebView and stays dark at all times for bedroom readability. Kitchen uses native Garage, Front Door and Driveway views and idle dimming. Home Assistant manages household sleep/away enforcement, volume and camera wake. Nearby rain or lightning brings up the native NOAA loop for five minutes during daylight. Kitchen keeps its next-hour forecast and rotating notices. The Storms Approaching slide can replay radar while the event remains active. Family location notices retain the reported place and time. The legacy Lovelace view retains its Recorder-backed 24-hour map. A closed Phyn valve requires review and confirmation from its detail screen. Kitchen's camera-enabled Crown LineageOS build supports true idle panel-off with local camera motion wake. Its device schedule changes the Home Assistant theme between light at 07:00 and dark at 19:00. Other clients follow their own system preference.

Kitchen, Office and Front Office use native Kiosk Satellite Garage and Front Door overlays with imported Home Assistant camera entities. The rack Office Show also has a native Driveway shortcut for lower-priority events. Kitchen prefers HLS on the Fire-class display.

### How it is wired into Home Assistant
This folder is referenced from `config/configuration.yaml` via:
- `lovelace.resource_mode: yaml`
- `lovelace.resources: !include dashboards/resources.yaml`
- `lovelace.dashboards: ...`
- `frontend.themes: !include_dir_merge_named dashboards/themes` loads the tablet palettes; the Kitchen Show uses the fixed-dark theme while the Bedroom Lovelace view can still follow client light/dark mode.
  - Default Overview YAML dashboard: `lovelace.dashboards.lovelace.filename: ui-lovelace.yaml`
  - Additional YAML dashboards: `filename: dashboards/<dashboard>/dashboard.yaml`
  - `dashboard-bedroom` is the canonical Bedroom desktop-review and future-hardware route; it is hidden from the sidebar and linked from the Bedroom Tablet snapshot on Systems' Kiosks tab. The current Android 5 Fire uses the equivalent lightweight renderer under `www/`.
  - `dashboard-kiosk-satellite-staging` is the hidden validation surface for the shared Kiosk Satellite camera view.
  - Systems' visible Kiosks tab sits immediately before Joanna and combines attention telemetry with the latest Bedroom Tablet, Kitchen Show, Office Show, and Front Office Show screenshots. Each Show checks its own connected native dashboard. Offline, page/app drift, power, and stale-screenshot faults join the shared Systems rollup. App updates remain advisory. Native voice status, assistant pipeline, and wake word are visible for all enrolled Shows.
  - Mini App local/public health leads Joanna's top status row; total 24-hour dispatches sit in Latest Activity, with AI Diagnostics at the bottom. Runtime & Memory retains failure details. Sustained failures appear in Systems Active Issues and the shared issue count, with persistent Repairs and independent mobile alerts.
  - Scheduled-job warnings and errors have separate entries in both Systems Active Issues and Joanna Runtime & Memory, including each job's detail and next check. The Systems badge counts those jobs individually; other health categories still count once. Warning rows remain amber even when a different job is in error. A bounded-summary remainder or unavailable telemetry stays visible.
  - The Systems Joanna page links to BearClaw Admin from Dispatch Trend and to a hidden AI Diagnostics subview that shows the latest OpenAI instructions and response together; package-classification diagnostics and retired QMD health telemetry are not shown.
  - Overview's second visible view is **Mobile**, a phone-first quick-control surface for garage doors, the front-door lock, thermostats, and compact household alerts.
  - Overview Home uses ordered production sections under `overview/sections/`; approved pilot edits now apply directly there.
  - Overview Home's **Windows** ribbon lists windows, doors, and sliders by their household names. Open contacts appear first in red, followed by amber **No Data** tiles and then green **Closed** tiles. Tap a contact for its history. Front Lock and Garage Doors follow the contacts. At the bottom, each Alarm MCU shows its Wi-Fi signal and uptime. Tap for signal history. Administrators can hold one controller and confirm a restart. The Systems dashboard links here from **Alarm MCUs** and lists current controller issues.
  - `dashboard-infrastructure` is presented as **Systems** while retaining its stable URL; it owns Home Water, Vacuum, Car telemetry and JuicePassProxy safety status, network, compute, storage, UPS power, and service drill-downs, including hidden WAN/Pi-hole/website detail views. Both Car Odometer tiles open a daily snapshot of the five-year TeslaMate visited map inside Home Assistant; hold either tile for odometer details. The local-file camera serves the private cached image. The first hourly check after 06:00 refreshes it, retaining the previous image if Grafana is unavailable. UPS Power shows 30 days of battery-transfer dates and durations for the garage UPS, office Eaton, and office CyberPower using the Marketplace UPS Card. Eaton status and alarm rows use the same guarded 24-hour acknowledgment policy as the overview; raw NUT readings remain in diagnostic attributes.

Note:
- Do not use legacy `lovelace.mode: yaml` (removed in Home Assistant 2026.8).

Lovelace resources are loaded from:
- `config/dashboards/resources.yaml` (referenced by `lovelace.resources`)

### Migration / Cutover Notes
- During migration you may have both storage dashboards (from the UI) and YAML dashboards (from this folder) at the same time.
- Do not try to create YAML dashboards with the same dashboard ID/key as an existing storage dashboard; remove/disable the storage version first in the UI.
- Once you confirm the YAML dashboards render correctly:
  - Hide or delete the old storage dashboards in **Settings -> Dashboards**.
  - Keep strategies/dynamic dashboards in storage (Map, Areas, etc.) unless you intentionally export them.

### Conventions
- Include paths in Lovelace YAML should use absolute container paths starting with `/config/`.
  - Example: `!include /config/dashboards/overview/partials/some_cards.yaml`
- Views are loaded using `!include_dir_list` and ordered by filename (prefix with `01_`, `02_`, etc.).
- Systems views are desktop-first and dense by default: use `type: sections`, `max_columns: 4`, and `dense_section_placement: true` on every standard view. The landing strip starts with Back to Overview and twelve category tiles. **Power** opens the whole-house Powerwall and equipment UPS units together. The 24-hour charge and reserve chart sits below Powerwall, with Power Resilience on the right on desktop. Tap Powerwall to open Energy. The transfer cards show 30 days of history, using grid status for Powerwall. **Alarm MCUs** shows **Online** or **Check MCUs** and opens Windows and Doors.
  - Use responsive `layout-card` grids with `min-content` rows inside full-width section wrappers so panels pack tightly without fixed-height gaps.
  - Keep related panels similar in height, avoid spacer cards, and verify both desktop and single-column mobile layouts.
  - Network uses linked panel headings for keyboard and screen reader access. The two Pi-hole service rows open controls. The blocking rows keep their confirmation prompts. TV and Roku remote keys and Lighting shortcuts use native buttons.
  - The Wi-Fi radios warning opens Network. Incomplete statistics need a telemetry check. Only a sustained stall with clients can request a separate recovery check.
  - The Pi-hole bars show the share of all queries blocked or served from cache across both servers over the last 24 hours. Pi-hole counts local DNS answers as cache hits. Tap either bar for details by server.
  - Keep WAN telemetry, compact dual Pi-hole controls, and current website health together on the Network view; reserve hidden subviews for detailed Pi-hole analytics and domain/monitor telemetry.
  - Every Website Health row opens Website Details. Next Internal Cert Expiry summarizes the earliest certificate served by a local HTTPS listener. The existing local report supplies each service, hostname, port and expiry. Keep registration dates separate. Systems shows a blue notice at seven days and a single Active Issue at 48 hours, on verification failures or after three hours without fresh data. The issue clears on a healthy report. No additional polling or phone notifications are needed.
  - Use primary KPI tiles as the canonical drill-down entry point instead of repeating navigation rows at the bottom of a view.
  - Treat NAS long-term statistics as the Docker capacity source of truth; keep host cleanup controls in full-width, single-column maintenance popups.
- Major Overview redesigns use a hidden `-staging` dashboard for review and keep production view paths unchanged until explicit promotion approval.
- Overview is the daily home page: preserve people, climate, lighting, cameras, weather, and frequently used controls while bubbling up a compact mix of actionable system state and key household context.
- Home Water and Vacuum live under Systems; personal Health remains under Overview. Detailed Salt Trends, Sprinklers, and Vacuum Map views are Systems subviews.
- **Our year in steps** on [Overview Health](overview/partials/health_sections.yaml) begins January 1, 2027. Individual cards use completed Apple Health exports. The shared card counts dates with both exports and shows the latest virtual Tesla trip match. Miles come from walking and running distance. Best days, Monday-to-Sunday weeks, full months, matched dates last year and a year-end review use the same source. Missing days and distance gaps are labeled. There are no daily goals or reminders.
- Walking notifications use the [existing record rotation](../packages/kiosk_tablet.yaml). An **On foot** heading, shoe print and step count distinguish a distance comparison from a real drive. A record stays in rotation for 48 hours from first discovery, including after a restart or corrected export. Existing personal bests keep their seven-day window. The native and browser displays share the same [notice model](../www/kiosk/ambient.js).
- [Overview Health](overview/partials/health_sections.yaml) uses a [seven-night template](https://github.com/CCOSTAN/Home-AssistantConfig/blob/3b9b7fb4783b780cde6c49c4130f7a8f5a24c3c5/config/dashboards/infrastructure/templates/button_card_templates.yaml#L1471) to compare each sleeper’s bed and get-up times with their own weekday or weekend pattern. The guide also shows how to estimate that window from a phone or lights using a standard History Graph. [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/GRtp3yM3CdU) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/track-sleep-home-assistant-phone-lights.html)
- Overview Health shows each person’s lifetime, daily and calendar-week refill volumes below their sleep tiles. Scan the shared cooler sticker with a registered phone and open the Home Assistant banner, or hold your Water Total tile and confirm from your own account. Each full bottle adds 40 US fl oz at refill time. The [hydration package](../packages/hydration.yaml) ignores repeats for 30 seconds per person. [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/GZgPD3FRRK4) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/11/track-water-bottle-refills-home-assistant-nfc.html)
- Vacuum keeps the cleaning plan, everyday controls, and consumables together. Its **Robot** tile opens native vacuum controls; **Current Room** and the **Live Map & Room Cleaning** row open the interactive current map. For manual cleans, press Stop before Return home. To cancel an automated cycle, switch On-Demand Cycle off, which stops the task and docks the robot. Camera calibration follows the current map instead of fixed coordinates.
- Vacuum uses the free Xiaomi Vacuum Map Card with the Dreame integration for zone, point, and room cleaning. Native controls provide start, pause, stop, and dock actions, cleaning mode, suction, mop moisture, auto-empty settings, and consumable maintenance.
- The free map opens in room mode with named selectors; choose rooms and press Run to start. Room IDs and display bounds are maintained in `infrastructure/partials/vacuum_map_rooms.yaml` from the current camera's `rooms` attribute. Regenerate that partial after remapping or splitting/merging rooms; camera calibration remains dynamic.
- Prefer card-native styling; treat `card_mod` as a last resort.
- Prefer CSS variables (`var(--*)`) over hardcoded hex colors.
- When using the Stitch MCP for inspiration, generation may exceed the tool timeout; wait and then fetch results via `stitch/list_screens` and `stitch/get_screen`.

### Notes
- Do not edit `config/.storage` by hand. Export once, then maintain the YAML files here.
- It is safe to restart Home Assistant after dashboard changes as long as a configuration check passes first.

**All of my configuration files are tested against the most stable version of home-assistant.**

<a name="bottom" href="https://github.com/CCOSTAN/Home-AssistantConfig#logo"><img align="right" border="0" src="https://raw.githubusercontent.com/CCOSTAN/Home-AssistantConfig/master/config/www/custom_ui/floorplan/images/branding/up_arrow.png" width="25" ></a>

**Still have questions on my Config?** <br>
**Message me on X :** [![Follow CCostan](https://img.shields.io/twitter/follow/CCostan)](https://www.x.com/ccostan)

<p align="center">
<a target="_blank" href="https://www.buymeacoffee.com/vCloudInfo"><img src="https://www.buymeacoffee.com/assets/img/BMC-btn-logo.svg" alt="Buy me a coffee"><span style="margin-left:5px">You can buy me a coffee</span></a><a target="_blank" href="https://www.buymeacoffee.com/vCloudInfo"><img src="https://www.buymeacoffee.com/assets/img/BMC-btn-logo.svg" alt="Buy me a coffee"></a>
<br>
<a href="https://eepurl.com/dmXFYz"><img align="center" border="0" src="https://raw.githubusercontent.com/CCOSTAN/Home-AssistantConfig/master/config/www/custom_ui/floorplan/images/branding/email_link.png" height="50" ></a><br>
<a href="https://www.vCloudInfo.com/p/affiliate-disclosure.html">
Affiliate Disclosure
</a></p>

Kitchen, Office and Front Office share the event overlays, screen policy, and 15-minute snapshot refresh. Kitchen leads the Kiosk Satellite fleet; its Echo Show 5 profile synchronizes voice, camera shortcuts, and kiosk behavior while preserving the compact dashboard, device identity, local brightness, and volume. Office and Front Office volume remain under the physical buttons.

The Office Show in Carlo's rack stays awake while his PC session is unlocked. When the session locks or becomes unavailable, it resumes local motion wake and idle dimming. The Front Office Show in Stacey's office uses motion wake throughout. Each dims after 90 idle seconds, then uses a plain black screen at zero backlight after two more minutes. True panel-off on this build enters Android doze and blocks camera access, so it remains disabled. The Echo Show 5 fleet profile preserves these local sleep settings, and shared policy reconciliation does not restart its idle timer. Kitchen's camera-enabled Crown build dims after 90 idle seconds and powers the panel off one minute later. Its front camera keeps the dashboard awake while movement continues and wakes it on approach. Motion processing stays local; detection snapshots, continuous snapshots, camera streaming and streamed microphone audio are disabled. Shared policy allows this native idle sleep without forcing the panel back on.

Systems Network includes managed switch health, PoE capacity, and named physical uplink/server/AP/camera port rows. Switch faults join the shared Systems issue count and Active Issues. The Datacenter summary shows the average CPU package temperature, hottest host, and reporting-host count. These are hardware temperatures, not ambient air readings; SSD readings are not mixed into them. Proxmox has separate 24-hour CPU temperature and host utilization graphs for all three hosts. Utilization uses a fixed 0-100 percent scale with 5-minute averages; hover values describe that historical interval, while the header shows the current reading. Recorder explicitly retains these final dashboard metrics. VM utilization and SSD diagnostic cards are omitted. All monitoring cards are read-only.

The Proxmox and Docker detail views show scheduled package updates in blue. The
Home, Mobile, and Systems issue counts use maintenance failures and faults.
Docker reports that still show pending updates or a reboot four hours after
their scheduled time also appear in Active Issues.

The Kiosks view links to the Nest Album subview. Refresh photo list requests the
latest cached thumbnails; there is no periodic album poll or framebuffer capture.
Tap a photo to toggle Keep (up to 10 within 45 personal photos). FIFO replaces only
unprotected photos, while the avatar stays separate. The Nest shows all photos in
shuffled rounds. An eleventh Keep is rejected visibly without releasing another.

### Joanna Security & Updates

The Joanna view includes a private security summary from the appliance's native read-only scheduler. The `sensor.joanna_security_updates` entity exposes aggregate counts and scan freshness. Review tiles open the internal Admin report directly (no token required); the vendor tile is informational. Vendor-only waits leave the main dashboards clear and remain amber inside the report. Actionable work, failed maintenance and missing coverage still warn. Configure the private destination in the local `bearclaw_security_admin_url` secret. Security summaries and raw poll snapshots are excluded from recorder; existing dispatch trends remain recorded. Detailed inventory, CVEs, and findings remain in appliance private state and are never committed to this repository. The Joanna Marketplace security tile shows Barkley coverage of installed integrations, dashboard cards and offered updates. Threats, high exposure, noteworthy update changes and missing scan evidence surface in Systems Active Issues. The Joanna security tile can copy a Codex review prompt directly, with a selection fallback when clipboard access is blocked. The prompt contains aggregate context and instructions to retrieve fresh private findings; it copies text only. Successful automatic maintenance, limited source-rebuild coverage and ordinary package retries remain quiet. The dashboard does not trigger updates or public issues.

### Shared household kiosk content

The Kitchen, Office Rack and Front Office Shows, Bedroom tablet and active Raven dashboard use the same camera priority. A person in Frigate's doorstep zone opens the Front Door camera until the person leaves. The Garage camera keeps first priority and the Driveway camera is next after the doorstep clears.

Kitchen, Office, Front Office, Bedroom and Raven use the notification model in `config/www/kiosk/ambient.js`. Add notification types and their entity dependencies there so all enrolled displays receive the same household information. Shared phone-notification entries retain the source feed's expiry and replacement rules. Kiosk renderers keep their own dimensions and interaction policies.

Seasonal presentation ([#2029](https://github.com/CCOSTAN/Home-AssistantConfig/issues/2029)) follows `sensor.holiday_lighting_mode`, the same automatic selection used by exterior lights and Joanna's avatar. `config/www/kiosk/ambient.js` owns the shared labels, lighting-derived palettes and local artwork paths. Home, Mobile and Systems reuse their existing section headers: a light seasonal background wash and a holiday image in the existing header-icon slot. No banner, row, spacing, card dimension or view layout is added or changed. Shows display seasonal artwork in the ambient panel, Bedroom places it beside the alarm text, and Raven reserves space beside the notice; the Nest already follows the same sensor through Joanna's portrait. Text and semantic status colors retain their meaning, while cameras, controls, and event/detail takeovers retain priority. Ordinary, unsupported and unavailable modes return to the normal presentation. No renderer contains holiday date rules. The seasonal artwork is served locally. Locally served Twemoji artwork and attribution are in `config/www/kiosk/seasonal/`. Aurora Glass remains inspiration only; no Aurora code or dependency is installed. Full-screen clip review and map views keep their dedicated layouts.

On the holiday itself, Home, Mobile, Systems, Kitchen and Bedroom show a small peek in the existing artwork slot. A character crosses the screen about 12 seconds later. At 45 seconds, the holiday's popup character peeks over the bottom edge at a larger size. Each viewport appearance lasts five seconds and the cycle repeats every 90 seconds. The Front Office and Office Echo Show 5s use static seasonal artwork because animated images can flash on those screens. Camera takeovers, urgent household alerts, waiting packages, water faults, grid outages, radar and kiosk details suppress the animations. The web displays respect reduced motion.

Home Assistant Marketplace installs updates to [Dashboard Holiday Popups](https://github.com/Pjarbit/dashboard-holiday-popups). The local holiday_artwork integration reads the installed release's illustrated gallery and discovers Character and Popup assets under each holiday heading. The holiday calendar publishes the matching local files on the actual household calendar date, including movable holidays. Multiple assets for the same role rotate every six minutes. A new holiday heading needs a matching calendar name or alias and a known date. Leave the upstream global overlay unconfigured so the household calendar and alert rules govern playback.

Systems > Kiosks groups five device captures and a branded Raven app card near the top, with six device-detail panels below. The Raven card shows TV-off or Roku app state, the current Roku app, Open Raven, and a Roku Remote link. It replaces the retired Samsung Haven browser iframe; it is a launch/status card rather than a screenshot. The Raven device panel has TV power, the manual-exit pause, automatic-launch state, last automatic launch, and links to both remotes. Its Automatic Raven launch row toggles `input_boolean.haven`, retaining the existing entity ID for compatibility. Turning it off pauses automatic Roku Home idle launches, for example during gaming; it does not close an app already on screen. The helper preserves its state across restarts and turns back on at 03:00 Home Assistant local time without waking the TV or launching Raven. Manual Open Raven launches the native Roku app through the existing action name. TV-off is normal and remains outside fleet health alerts. Raven portraits are dimmed and grayscale while away, with each person's configured home locations retaining full color.

Raven is the active TV dashboard; Samsung Haven is retired from the Home Assistant dashboard interface. The native Roku Raven dashboard ([#2030](https://github.com/CCOSTAN/Home-AssistantConfig/issues/2030)) shows Front Door, Front Lawn, Driveway and Garage in one live four-camera mosaic, with thin dividers and no camera labels. The low-resolution stream runs at ten frames per second; five-second snapshots load offscreen before replacing the previous image when live video is unavailable. A house-status ribbon and family presence remain visible while current/three-day weather with away locations rotates with daily energy/water totals and the approved family agenda. Water keeps its gallon unit; energy uses kWh. Garage-open, windows-open and unlocked-door tiles turn red; cooling stays blue. The Front Door tile follows the lock independently of its door contact. Existing Garage, Front Door and Driveway priority decisions from `sensor.kiosk_active_camera_view` replace the wall with one muted live camera, with snapshot fallback. Birdseye is not selected automatically. Household notices and year-round seasonal artwork reuse the canonical kiosk model and shared holiday mode. Guest/vacation mode and stale or disconnected data hide private agenda/location details. The app tile and splash use vCloud Info branding. Open Raven remains available in the interface; there is no separate Alexa demo helper.

Automatic launch requires two minutes on Roku Home, the TV on for two minutes, Raven enabled, and no manual-exit pause. Back/Home exit natively and start a restoring 15-minute pause. The display bridge checks the current Roku app again before launching, so paused streaming apps are not treated as idle Home. Samsung input-switch and Exit handoffs are retired. The Roku Remote subview sends native Roku Home, Back, directional, Select, Options and Play commands; the separate TV Remote keeps Samsung menu navigation available. Stable internal IDs and the shared display-client code are retained for Raven compatibility. The bridge renews its read-only HA session and camera authentication; the Roku stores only its scoped display connection. After a detected Roku reboot/network recovery, HA reloads only the living-room Roku integration. App/bridge source belongs to its own service, outside this HA repository. Private endpoints, keys and entity mappings stay outside Git.

OneNote account indexes show blue Indexing or Recovering while automatic work is pending. These states do not increase the Systems issue count. Amber warnings indicate operator attention after the appliance recovery workflow; the row includes the reason.
