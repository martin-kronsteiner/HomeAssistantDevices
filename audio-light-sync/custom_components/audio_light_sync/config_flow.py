"""Set up the selected light and display the local pairing path."""

from typing import Any

import probatio

from homeassistant import config_entries
from homeassistant.components import webhook
from homeassistant.core import callback
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .const import CONF_LIGHT_ENTITY, CONF_WEBHOOK_ID, DOMAIN


class AudioLightSyncConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """One audio companion per installation in the first version."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(
                title="Audio Light Sync",
                data={CONF_LIGHT_ENTITY: user_input[CONF_LIGHT_ENTITY],
                      CONF_WEBHOOK_ID: webhook.async_generate_id()},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema({
                probatio.Required(CONF_LIGHT_ENTITY): EntitySelector(
                    EntitySelectorConfig(domain="light")),
            }),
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
