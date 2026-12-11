"""Require an explicit admin decision in the native Home Assistant Repairs flow."""

from homeassistant.components.repairs import RepairsFlow
from homeassistant.helpers import issue_registry as ir

from . import DOMAIN


class MarketplaceRiskFlow(RepairsFlow):
    async def async_step_init(self, user_input=None):
        issue = ir.async_get(self.hass).async_get_issue(DOMAIN, self.issue_id)
        if not issue or not issue.active:
            return self.async_abort(reason="risk_changed")
        return self.async_show_menu(
            step_id="init", menu_options=["accept", "keep_open"],
            description_placeholders=issue.translation_placeholders,
        )

    async def async_step_accept(self, user_input=None):
        bridge = self.hass.data.get(DOMAIN)
        if bridge is None:
            return self.async_abort(reason="unavailable")
        error = await bridge.accept(self.issue_id)
        if error:
            return self.async_abort(reason=error)
        return self.async_create_entry(data={})

    async def async_step_keep_open(self, user_input=None):
        return self.async_abort(reason="keep_open")


async def async_create_fix_flow(hass, issue_id, data):
    return MarketplaceRiskFlow()
