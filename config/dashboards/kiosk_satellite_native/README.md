# Kiosk Satellite dashboards for the Echo Shows

The fleet bundle contains the shared cards plugin, three room dashboards and a Kitchen List import. The rack and Front Office use a three-row clock and notice band above two 16:9 cameras. Kitchen has the local hourly forecast, two cameras and a larger household notice band.

[![Watch on YouTube](https://img.shields.io/badge/Watch-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/V_PRWiziB6s) [![Read the guide](https://img.shields.io/badge/vCloudInfo-Written%20guide-21759B?logo=wordpress&logoColor=white)](https://www.vcloudinfo.com/2026/12/kiosk-satellite-native-dashboards-echo-show.html)

Kitchen pins music beside the household notice, with larger seasonal artwork beside the notice text and holiday-day animations inside that panel. Both Show 5s pin the cover in the upper-right corner while music plays, with static seasonal artwork below it when available. Beside the artwork, the track and artist alternate with the next household notice every ten seconds. Tapping a notice opens that item. The card reads `sensor.living_room_nest_now_playing` and `image.living_room_nest_music_art`. The heading names the active speaker or group. The household music feed supplies album art or Joanna’s portrait. Returning to idle restores the full notice, with seasonal artwork beside its text.

## Kitchen shopping list

Adding an item to the shared shopping list opens `kitchen-list#shopping` on the Kitchen Show for 75 seconds. Each addition restarts the countdown. Tap the X to close it early. The kiosk returns to the previous screen even if Home Assistant disconnects. The card shows up to 30 open items and counts any extras.

Import `kitchen-list.ksdashboard.json` as **Kitchen List** with the path `kitchen-list`. Limit its section and both To-do cards to the Kitchen Show. Keep `kitchen` as the start dashboard. The separate view scales the translucent popup and its checkboxes together at 170% without resizing the clock or cameras. The panel uses 95% of the display width and scrolls when the list outgrows the screen.

Tap an item or its checkbox to mark it completed on the shared list. It drops off the popup and stays in the completed history. Tap **Undo** within five seconds to put it back. The rest of the card ignores taps so the full To-do screen stays closed.

Use the same `todo` entity for the card and the `todo.item_added` trigger in [the native kiosk package](../../packages/office_kiosk_native.yaml). For Alexa, choose the Alexa Media Player shopping list. It receives list changes from Amazon, including requests made on an Echo Dot. Sync can lag, and the list event does not identify which speaker heard the request. If two integrations mirror the list, select only one.

Set `kitchen_kiosk_shopping_list` in Home Assistant secrets and pass its entity ID to the builder, for example `python build.py OUTPUT_DIRECTORY --shopping-list todo.shopping_list`. The default is `todo.shopping_list`. Keep the list visible in Kiosk Satellite's To-do settings. The Kitchen popup was tested with Kiosk Satellite 2026.12.36.

The automation skips additions during camera views, shared detail pages, radar, household screen-off periods and disconnections. Missed additions are not replayed. Alexa can return older completed items when a removal frees space on a page. Home Assistant sees new IDs, so the automation checks them against the open items before waking the display.

To verify, add an item by voice, add another in Home Assistant before the first timeout and check that the list stays up for 75 seconds after the second addition. Checking off or removing an item updates the open card without reopening it.

## Install or restore

Install the notice feed dependency inside the Home Assistant container. The feed loads it from the mounted configuration directory, so it survives container replacement.

```sh
uv pip install --python /usr/local/bin/python3 --only-binary :all: --no-deps --target /config/deps/office-kiosk quickjs-ng==0.18.0.2
```

The feed polls every 15 seconds. In Home Assistant, verify that `sensor.office_kiosk_native_feed` and `sensor.show_household_native_feed` both become `ready`.


1. Use Kiosk Satellite 2026.12.3 or later and this repository's Home Assistant kiosk configuration. Configure each Show's authenticated native-status endpoint in Home Assistant.
2. Unpack the fleet ZIP. Install and enable `office-kiosk-cards.zip` in the plugin manager on each Show.
3. Import each room's JSON once into the fleet dashboard catalog. The expected dashboard paths are `office-rack`, `front-office` and `kitchen`. Limit all sections of each dashboard to its intended kiosk. Keep the supplied detail visibility conditions.
4. Choose the corresponding room's dashboard as the local start dashboard in Classic navigation. Under Native Dashboards → User Interface, select the Household skin and a color background of RGB 11, 16, 23. Set native Text scale to 200% in Kitchen and 160% on the Office Shows for detail pages and camera labels. Leave UI scale at 100% to keep the camera and notice rows in view. The skin keeps notification panels dark in both device themes. Check the clock, cameras, notice and native connection on the physical screen.

The package notice opens a current front-door still and the classifier's last check time. Close or expiry of the three-minute detail timer returns to the native home. Tap the clock or Kitchen forecast for the official Melbourne NWS station loop. The existing daylight weather trigger and replay notice use the same native radar section. NOAA prints the observation time in each frame. The loop refreshes every five minutes while displayed. Kitchen retains its next-hour forecast and household notice band during radar.

The family notice shows the reported place and its arrival time. Older arrivals use abbreviated month names (for example, "Since Dec 6"). The shared notice model reads numeric dates from the household Places sensors in day/month order. Kiosk Satellite 2026.12.3 has no geographic history card, so the Shows omit the trail map. NWS instructions, open entries, water-system alerts, hot-water readings and Systems details all open natively. A closed main water valve requires a separate review action and a hold to confirm restoration.

Notices pair a category stripe and icon with the alert title. Tap anywhere on a notice to inspect the displayed item. Informational and Systems details open only in the tapped room and dismiss after three minutes or with Close. Existing package, radar and actionable household alerts retain their shared event behavior. The card owns the full tap area so its feed sensor never becomes the detail target. Water alerts show measured values in individual tiles. Notices use the existing holiday palette and artwork. Both Echo Show 5s use static decorations. Kitchen uses the same exact-day eligibility and GIFs as the existing dashboard, with the small appearance, crossing and larger peek in its lower notice band. Alerts and camera takeovers retain priority.

To restore Lovelace as the permanent home, set the room's previous start URL and change its expected health route in Home Assistant and the update verifier.

## Build

With Python 3 and ImageMagick 7 installed, run `python build.py OUTPUT_DIRECTORY` from this directory. The builder rasterizes the repository's licensed seasonal SVGs, bundles their attribution, and produces both individual imports and a versioned fleet ZIP. It requires no device credentials.
