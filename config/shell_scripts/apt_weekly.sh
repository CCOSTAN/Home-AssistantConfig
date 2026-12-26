#!/usr/bin/env bash
set -euo pipefail

# Daily overnight APT maintenance for Docker hosts (host-specific staggered timers).
# Posts results to Home Assistant webhook and optionally schedules reboot when required.

WEBHOOK_URL="$1"
HOST_NAME="${2:-$(hostname -s)}"
REBOOT_DELAY_MINUTES="${3:-}"

if [[ -z "$WEBHOOK_URL" ]]; then
  echo "Usage: $0 <webhook_url> [host_name] [reboot_delay_minutes]" >&2
  exit 1
fi

AUTO_REBOOT=false
if [[ -n "$REBOOT_DELAY_MINUTES" ]]; then
  if [[ "$REBOOT_DELAY_MINUTES" =~ ^[0-9]+$ ]]; then
    AUTO_REBOOT=true
  else
    echo "reboot_delay_minutes must be a non-negative integer" >&2
    exit 1
  fi
fi

log() { echo "[$(date --iso-8601=seconds)] $*"; }

APT_OPTS=(-o Acquire::ForceIPv4=true -o DPkg::Lock::Timeout=300)
UPDATED=false
REBOOT=false
MESSAGE=""

# Share apt.systemd.daily's lock across the check and upgrade. Close the
# descriptor in APT children so restarted services cannot inherit the lock.
log "Waiting for scheduled APT maintenance"
exec 9>>/var/lib/apt/daily_lock
if ! flock -w 300 9; then
  MESSAGE="timed out waiting for scheduled APT maintenance"
elif ! apt-get "${APT_OPTS[@]}" update -qq 9>&-; then
  MESSAGE="apt-get update failed"
fi
if [[ -n "$MESSAGE" ]]; then
  exec 9>&-
  log "$MESSAGE"
  curl -sS -X POST -H 'Content-Type: application/json' -d "{\"success\":false,\"updated\":false,\"packages\":0,\"reboot_required\":false,\"message\":\"$MESSAGE\"}" "$WEBHOOK_URL"
  exit 1
fi

UPGRADABLE="$(apt list --upgradable 2>/dev/null | tail -n +2 || true)"
PACKAGES=0
SECURITY_PACKAGES=0
if [[ -n "$UPGRADABLE" ]]; then
  PACKAGES="$(printf '%s\n' "$UPGRADABLE" | sed '/^[[:space:]]*$/d' | wc -l)"
  SECURITY_PACKAGES="$(printf '%s\n' "$UPGRADABLE" | grep -Ec '(^|,|-)(security|esm-apps-security|esm-infra-security)(,|/|[[:space:]]|$)' || true)"
fi

if [[ "$PACKAGES" -gt 0 ]]; then
  log "Applying upgrades ($PACKAGES pending)"
  if apt-get "${APT_OPTS[@]}" -y upgrade --with-new-pkgs 9>&-; then
    UPDATED=true
  else
    MESSAGE="apt-get upgrade failed"
  fi
else
  log "No packages to upgrade"
fi

if [[ -z "$MESSAGE" ]]; then
  log "Autoremoving stale packages"
  apt-get "${APT_OPTS[@]}" -y autoremove 9>&- >/dev/null 2>&1 || true
fi
exec 9>&-

if [[ -f /var/run/reboot-required ]]; then
  REBOOT=true
fi

payload=$(cat <<JSON
{
  "host": "${HOST_NAME}",
  "success": $( [[ "$MESSAGE" == "" ]] && echo true || echo false ),
  "updated": $( $UPDATED && echo true || echo false ),
  "packages": $PACKAGES,
  "security_packages": $SECURITY_PACKAGES,
  "reboot_required": $( $REBOOT && echo true || echo false ),
  "auto_reboot_scheduled": $( [[ "$REBOOT" == true && "$AUTO_REBOOT" == true && "$MESSAGE" == "" ]] && echo true || echo false ),
  "reboot_delay_minutes": ${REBOOT_DELAY_MINUTES:-0},
  "message": "${MESSAGE}"
}
JSON
)

log "Posting results to Home Assistant"
curl -sS -X POST -H 'Content-Type: application/json' -d "$payload" "$WEBHOOK_URL" || true
if [[ -n "$MESSAGE" ]]; then
  exit 1
fi

if [[ "$REBOOT" == true && "$AUTO_REBOOT" == true ]]; then
  shutdown -c >/dev/null 2>&1 || true
  if [[ "$REBOOT_DELAY_MINUTES" -eq 0 ]]; then
    log "Reboot required; rebooting immediately."
    shutdown -r now "APT maintenance reboot"
  else
    log "Reboot required; scheduling reboot in ${REBOOT_DELAY_MINUTES} minute(s)."
    shutdown -r +"$REBOOT_DELAY_MINUTES" "APT maintenance reboot"
  fi
fi
