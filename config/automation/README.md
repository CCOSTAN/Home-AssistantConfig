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

Event-driven automations that sit outside the self-contained packages. These tie motion, presence, weather, and time-of-day signals together for real rooms and routines.

### Quick navigation
- You are here: `config/automation/` (standalone automations)
- [Repo overview](../../README.md) | [Config index](../README.md) | [Packages](../packages) | [Scripts](../script) | [Scenes](../scene)

![Home Assistant header](https://i.imgur.com/vjDH1LJ.png)

### Featured files to browse

Camera-verified garbage and recycling reminders: [`garbage_day_garage.yaml`](Speech/garbage_day_garage.yaml) [![Watch smarter garbage reminders](https://img.shields.io/badge/Watch-Smarter%20Garbage%20Reminders-FF0000?logo=youtube&logoColor=white)](https://youtu.be/zcCrtwcw-S4) [![Garbage reminders blog](https://img.shields.io/static/v1?label=vCloudInfo&message=Garbage%20Reminders&color=21759B&logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/10/home-assistant-frigate-garbage-bin-reminders.html)

| File | Why it matters |
| --- | --- |
| [`garage_entry_light.yaml`](garage_entry_light.yaml) | Z-Wave door sensor + motion-controlled garage entry lighting from the garage automation walkthrough. [YouTube](https://youtu.be/wFO0H5zgnzk) |
| [`driveway_parked_car.yaml`](driveway_parked_car.yaml) | Frigate driveway-zone alert that notifies both parents with a camera preview, sends its household announcement through the LLM speech engine, and starts a full-screen Driveway takeover on both kiosks after the zone's 30-second loitering threshold. Guest mode snoozes all three actions without changing manual notification settings; after it ends, only a new occupancy detection alerts. The camera clears with occupancy or after ten minutes. [YouTube](https://youtu.be/X9qrywP3XS0) [Blog post](https://www.vcloudinfo.com/2026/09/home-assistant-frigate-driveway-car-alert.html) | Blue car sender icon: [Notification icon tip](https://youtu.be/TMfdxv-WprM) [Notification icon guide](https://www.vcloudinfo.com/2026/10/home-assistant-ios-notification-icons.html)
| [![Samsung TV YAML](https://img.shields.io/badge/GitHub-Samsung%20TV-lightgrey?logo=github&logoColor=black)](../packages/samsung_tv.yaml) | A separate automation uses the same driveway car zone to show a one-minute preview on the Samsung during Roku playback. | [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/NNLr6tX09AE) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/home-assistant-samsung-tv-camera-popups.html) |
| [`zone_access_code_reminders.yaml`](zone_access_code_reminders.yaml) | Private per-person notifications for Adriano Gym and DeSantis Home, with stable tags that replace the previous push and codes loaded from `secrets.yaml`. [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/pBXMJpQBmrs) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/11/home-assistant-zone-door-code-notifications.html) |
| [`kitchen_sink_circadian.yaml`](kitchen_sink_circadian.yaml) | Sink light tunes its white temperature while on and starts automatically only for a 07:00-20:00 morning, confirmed bed-exit, or low-light event. Timer, sun, restart, and bed-entry updates respect an off light; TV, office work, guest mode, and bedtime gates remain. Kitchen Show illuminance avoids starts in an already-bright room. |
| [`dark_rainy_day.yaml`](dark_rainy_day.yaml) | Weather-aware lighting with an occupied/dim first-floor check and on-demand exterior camera corroboration before rain-driven lights or speech. Dry, uncertain, stale, watering, or failed checks skip the rain action; lightning lighting and safety alerts remain independent. |
| [`good_night.yaml`](good_night.yaml) | Whole-house shutdown and lock-up routine. |
| [`late_night_brightness_guard.yaml`](late_night_brightness_guard.yaml) | Scoped 20:00-06:00 brightness cap for direct user-activated living-room and outdoor front-light groups; nested scene and automation contexts are excluded. [Watch Night Brightness](https://youtu.be/XRciHrQhcxk) [Night Brightness blog](https://www.vcloudinfo.com/2026/10/home-assistant-nighttime-light-brightness-automation.html). The article also provides a portable whole-house alternative; it does not change this scoped rule. |
| [`late_night_helper.yaml`](late_night_helper.yaml) | Nighttime arrival path with the living-room M1 front-right light explicitly limited to 25% brightness. |
| [`late_night_outside_helper.yaml`](late_night_outside_helper.yaml) | After dark, opening the front door for two seconds brightens the exterior and starts the [indoor foyer routine](../script/front_door_foyer_lighting.yaml). Closing the door starts a five-minute indoor fade to off. The front scene transitions to seasonal colors for five minutes after the front door and garage are closed. Supported fixtures fade and others switch immediately. A new opening brightens the entry again. The arrival timer and [light watchdog](System/watchdog_light.yaml) defer to the foyer routine while it runs. |

The [bathroom accents](master_bath_accents.yaml) both turn on at sunset when the family is home or when the family arrives after dark. The first person getting into bed leaves the lights on for anyone still up. Bedtime shutoff requires each person to be in bed or away. An unavailable bed sensor cannot establish occupancy. A confirmed bed exit turns on just the first accent for an overnight trip.

The [Echo Glow automation](echo_glow_accents.yaml) follows the kitchen accents by default and the bathroom accents at bedtime, both at 50%. Living room accents take priority and use a 50% minimum. During Roku playback or pause, the Glow holds steady gold at 50% while the living room accents are on. An active entry alert overrides every mode with red.

The [living room entry alert](living_room_color_defaults.yaml) turns the room red when a monitored entry opens or a garage door stays open for five seconds. As soon as the last entry closes, lamps that were on return to golden yellow at their previous brightness. Lamps that were off turn back off. The alert waits up to 15 seconds for their off reports. Once the entries are secure and the alert is idle, a bulb reporting stale red can be corrected to yellow individually. The [sunset routine](Timed_Triggers/sunset_turn_on.yaml) starts the living room accents at 2700 K. If an entry alert is active, it waits up to ten minutes for the alert to finish before applying the warm color.

I used Spook’s X-ray to follow [TV Time](tv_time_on_and_off.yaml) from Roku playback to the scene that turns the TV light gold. [Trigger Dump](System/trigger_dump.yaml) shows how a label in a template can look like an entity ID. [![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/i19lOFvRDiY) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/spook-6-home-assistant-xray-ai-tools.html)

TV Time ignores Raven playback and changes lighting only when both bed sensors explicitly report unoccupied. Missing Roku app IDs or unavailable bed sensors leave lighting unchanged.

At bedtime, [landscape lighting](../packages/landscape_lighting.yaml) switches the back outlet off once each person is in bed or away. The front outlet stays on through a randomized delay of at least one minute. The [bed-presence AMP routine](good_night.yaml) handles indoor equipment separately.

[Login Failure](System/bad_logins.yaml) writes to the Activity Feed when Home Assistant adds or updates its failed-login notification.

### Tips
- Use these as patterns if you are migrating UI-created automations out of `automations.yaml`.
- Most automations expose helpers (input booleans, scenes) so you can extend them without editing IDs.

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
