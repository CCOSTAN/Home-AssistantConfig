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

Longer-running shell helpers referenced by automations, packages, or cron. Anything from git updates to basketball stat scrapes lives here.

### Quick navigation
- [Repo overview](../../README.md) | [Config index](../README.md)

![Home Assistant header](https://i.imgur.com/vjDH1LJ.png)

### Featured files to browse
| File | Why it matters |
| --- | --- |
| [Recorder workload](recorder_workload.py) and [snapshot runner](mariadb_snapshot.py) | Cache completed daily state counts and rank monthly writers for the [Systems database charts](../dashboards/README.md#recorder-database-history). |
| [HAUpdate.sh](HAUpdate.sh) | One-command Home Assistant update helper. |
| [`holiday_countdowns.py`](holiday_countdowns.py) | Local countdowns and perpetual holiday/flag calendars using weekday rules, python-dateutil for Gregorian Easter, and hdate for 25 Kislev. Reads public events from `www/json_data` and optional private recurring dates from `secrets/household_holidays.json`. Uses the container's local timezone and installed libraries; no API key or network call. Actual dates are used, rather than substitute workdays. Preview with `python3 holiday_countdowns.py chanukkah --date 2026-10-15`. [Watch local holiday countdowns](https://youtu.be/QzrfDFA7htc) [Local holiday countdowns blog](https://www.vcloudinfo.com/2026/10/home-assistant-local-holiday-countdowns-python-codex.html) |
| [apt_pending_check.sh](apt_pending_check.sh) | On-demand, read-only APT pending-count reporter for the Docker host maintenance dashboard. |
| [apt_weekly.sh](apt_weekly.sh) | Daily package maintenance waits up to five minutes for Ubuntu's scheduled APT job, reports the result to Home Assistant, and can schedule a required reboot after success. |
| [apt_reboot_report.sh](apt_reboot_report.sh) | Boot-time and 15-minute reboot-state reconciliation through the existing webhook. Clears a verified obsolete reboot flag while preserving pending packages, failures and maintenance timestamps. The companion timer recovers missed reports after HA restarts. |
| [unifi_radio_health.py](unifi_radio_health.py) | Check two complete five-minute samples per radio. Missing statistics are reported separately from stalled traffic. [Wireless alerts](../packages/wireless.yaml) |
| [joanna_mini_app_health.py](joanna_mini_app_health.py) | Check the Joanna web app, its JavaScript and CSS, and the signed-out unlock response at the origin and public route. The old bookmark page alone cannot prove the app works. |
| [teslamate_visited_snapshot.py](teslamate_visited_snapshot.py) | Cache a daily Grafana visited-map PNG for Home Assistant's Local file camera, retaining the last good image on failure. |
| [`basketball.yaml`](basketball.yaml) | ESPN stat scraping helper used by sensors. |
| [Jinja Code.py](Jinja Code.py) | Reference Jinja snippets for templating. |

The holiday calculator uses actual calendar dates, rather than substitute weekdays for work holidays. In the public files under `www/json_data`, `static` maps `M/D` to recurring public holidays and `dynamic` accepts one-off public events keyed by `MM/DD/YYYY`. Put personal recurring events in `config/secrets/household_holidays.json` as a JSON object such as `{"6/1": "Example occasion"}`. This optional, Git-ignored file stays outside the web directory. A personal occasion takes precedence when it shares a date with a public holiday. Floating events come from the calculator and appear in the existing sensor attributes. Calendar, lighting-boundary, and speech checks run in the existing holiday validation gate.

### Bedtime audio on Windows

[SleepIQ](../packages/sleepiq.yaml) drives two HASS.Agent buttons. The daytime Wake on LAN schedule is independent. Getting out of bed for two minutes on a Saturday restores audio without waking the computer.

1. Install PowerShell 7 for Windows and run HASS.Agent in the signed-in session. The script uses the NAudio libraries bundled with the desktop client. The tested version was 2.3.0-beta2.
2. Copy [bedtime_audio.ps1](bedtime_audio.ps1) into the current user's HASS.Agent folder beside the `Client` directory. Keep that copy and its state writable only by trusted users. The local script saves the original endpoint ID, exact volume and mute flag before muting.
3. In **HASS.Agent → Commands**, create two **Powershell** commands with **Entity Type** set to **Button**. Paste one fixed line into each command. Use the desktop client and leave MQTT payloads out of the command text.

```powershell
& (Join-Path $env:ProgramFiles 'PowerShell\7\pwsh.exe') -NoProfile -NonInteractive -File (Join-Path $env:LOCALAPPDATA 'HASS.Agent\bedtime_audio.ps1') -Mode Bedtime
```

```powershell
& (Join-Path $env:ProgramFiles 'PowerShell\7\pwsh.exe') -NoProfile -NonInteractive -File (Join-Path $env:LOCALAPPDATA 'HASS.Agent\bedtime_audio.ps1') -Mode Restore
```

4. Find both buttons under **MQTT** in Home Assistant. Substitute your button IDs and bed sensor in the Bedtime Audio automation. Press Bedtime and Restore once while watching the Windows mixer. To inspect the current level, mute flag and pending state without changing audio, run the same command with `-Mode Status`.

Repeat presses keep the first snapshot. Restore targets the original output, leaves an existing mute or a manual unmute alone, and consumes the snapshot once. The agent saves the latest result in `bedtime-audio-last.json`. A missing bed reading cancels a pending exit. A new reading, startup, automation reload or button reconnection checks the current occupancy again. If the original output is disconnected, reconnect that output and press Restore again. Never substitute a different output.

### Tips

- The TeslaMate snapshot helper reads its private Grafana render URL and authentication data from local secrets. Grafana must have an image renderer configured. The `Tesla Visited Map` Local file camera points to `image/teslamate_visited.png` under the Home Assistant configuration directory. The hourly sensor checks the cache and refreshes after 06:00 America/New_York; its timestamp and `stale`/`last_error` attributes expose refresh health. Cached images and credentials remain outside source control.
- Make scripts executable and test them manually before wiring into HA.
- Document expected env vars or secrets at the top of each script.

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
