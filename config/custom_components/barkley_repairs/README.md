# Barkley Repairs

Home Assistant administrators can review an installed Marketplace revision or offered update in **Settings → System → Repairs**. Open the Barkley item to review its exposure and choose **Accept current risk**. The decision clears that exact finding in Security & Updates and its dashboard summaries. Reopen an accepted decision from Security & Updates. **Keep open** leaves it queued. Home Assistant's **Ignore** hides only the local repair.

The integration uses the existing private Security & Updates report URL in the BearClaw package. It polls the compact review feed once a minute. Each issue is keyed to the scanner's exact decision ID. Accepted, resolved and superseded findings clear after a successful reconciliation. An unavailable feed or an incomplete scan preserves existing issues. The scanner continues to run on its existing schedule.
