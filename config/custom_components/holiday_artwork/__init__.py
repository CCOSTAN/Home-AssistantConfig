"""Read the installed release's illustrated gallery through Home Assistant Marketplace."""
import asyncio
import json
import re
from pathlib import Path

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.util.file import write_utf8_file_atomic

DOMAIN = "holiday_artwork"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
REPOSITORY_ID = "1461876558"
IMAGE_ROW = re.compile(
    r'^\s*\|\s*<img\s+[^>]*src="(?:\./)?custom_components/dashboard_holiday_popups/defaults/'
    r'([a-zA-Z0-9_-]+\.(?:gif|webp|apng|png))"[^>]*>\s*\|[^|]*\|\s*(Character|Popup)\s*\|',
    re.IGNORECASE,
)


def parse_gallery(markdown):
    """Group the publisher's animation rows by their own holiday headings."""
    gallery = {}
    heading = ""
    for line in markdown.splitlines():
        if line.startswith("#"):
            heading = line[5:].split(" (", 1)[0].strip() if line.startswith("#### ") else ""
        elif heading and (match := IMAGE_ROW.match(line)):
            kind = "pass" if match[2].lower() == "character" else "peek"
            files = gallery.setdefault(heading, {}).setdefault(kind, [])
            if match[1] not in files:
                files.append(match[1])
    return gallery


def read_version(path):
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
        return stored.get("version") if stored.get("groups") else None
    except (OSError, ValueError, AttributeError):
        return None


async def async_setup(hass: HomeAssistant, config):
    lock = asyncio.Lock()
    cache = Path(hass.config.path(".cache", "holiday-artwork-gallery.json"))

    async def refresh(call: ServiceCall):
        async with lock:
            entries = hass.config_entries.async_loaded_entries("marketplace")
            if not entries:
                raise HomeAssistantError("Marketplace is unavailable")
            repo = entries[0].runtime_data.repositories.get_by_id(REPOSITORY_ID)
            if not repo or not repo.data.installed_version:
                raise HomeAssistantError("Install Dashboard Holiday Popups in Marketplace")
            version = repo.data.installed_version
            if await hass.async_add_executor_job(read_version, cache) == version:
                return
            groups = parse_gallery(await repo.async_get_readme_contents(version=version))
            if not groups:
                raise HomeAssistantError("No animation groups found in the release gallery")

            def save():
                cache.parent.mkdir(exist_ok=True)
                write_utf8_file_atomic(str(cache), json.dumps({"version": version, "groups": groups}))

            await hass.async_add_executor_job(save)

    hass.services.async_register(DOMAIN, "refresh_catalog", refresh)
    return True
