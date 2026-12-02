"""Home Assistant controls for analysis thresholds and ring colors."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, NUMBER_SETTINGS


async def async_setup_entry(hass, entry, async_add_entities):
    runtime = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [AudioLightSyncNumber(entry, runtime, key, spec)
         for key, spec in NUMBER_SETTINGS.items()]
    )


class AudioLightSyncNumber(NumberEntity):
    """One HA-persisted setting."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry, runtime, key, spec):
        self._runtime = runtime
        self._key = key
        minimum, maximum, step, unit, _default = spec
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_mode = NumberMode.SLIDER
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            translation_key="audio_light_sync",
        )

    @property
    def native_value(self):
        return self._runtime.value(self._key)

    async def async_set_native_value(self, value):
        await self._runtime.set_value(self._key, value)
        self.async_write_ha_state()
