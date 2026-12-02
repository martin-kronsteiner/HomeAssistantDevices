"""Set up the selected light and display the local pairing path."""

from typing import Any

import probatio

from homeassistant import config_entries
from homeassistant.components import webhook
from homeassistant.core import callback
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .const import CONF_LIGHT_ENTITY, CONF_WEBHOOK_ID, DOMAIN
from .device_selection import supports_color


def light_schema():
    return probatio.Schema({
        probatio.Required(CONF_LIGHT_ENTITY): EntitySelector(
            EntitySelectorConfig(domain="light")),
    })


class AudioLightSyncConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """One audio companion per installation in the first version."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        errors = {}
        if user_input is not None and not supports_color(
                self.hass.states.get(user_input[CONF_LIGHT_ENTITY])):
            errors[CONF_LIGHT_ENTITY] = "color_required"
        elif user_input is not None:
            return self.async_create_entry(
                title="Audio Light Sync",
                data={CONF_LIGHT_ENTITY: user_input[CONF_LIGHT_ENTITY],
                      CONF_WEBHOOK_ID: webhook.async_generate_id()},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=light_schema(),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None):
        """Change the controlled light without replacing the PC pairing."""
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None and not supports_color(
                self.hass.states.get(user_input[CONF_LIGHT_ENTITY])):
            errors[CONF_LIGHT_ENTITY] = "color_required"
        elif user_input is not None:
            return self.async_update_reload_and_abort(
                entry,
                data_updates={CONF_LIGHT_ENTITY: user_input[CONF_LIGHT_ENTITY]},
                reload_even_if_entry_is_unchanged=False,
            )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                light_schema(), entry.data),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return AudioLightSyncOptionsFlow()


class AudioLightSyncOptionsFlow(config_entries.OptionsFlow):
    """Show the pairing path to the Home Assistant owner."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(
                data=dict(self.config_entry.options),
            )
        path = webhook.async_generate_path(self.config_entry.data[CONF_WEBHOOK_ID])
        return self.async_show_form(
            step_id="init",
            description_placeholders={"webhook_path": path},
            data_schema=probatio.Schema({}),
        )
