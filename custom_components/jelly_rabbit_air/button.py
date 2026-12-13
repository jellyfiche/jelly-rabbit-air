"""Reset filter life: for after a new filter. Sets the remaining life back to the full life."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity

RESET = ButtonEntityDescription(key="reset_filter_life", translation_key="reset_filter_life", entity_category=EntityCategory.CONFIG)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    if coordinator.state.get("filter_timer") is not None:
        async_add_entities([ResetFilterLife(coordinator, RESET)])


class ResetFilterLife(RabbitAirEntity, ButtonEntity):
    async def async_press(self) -> None:
        nominal = self.state_data.get("filter_timer")
        if not isinstance(nominal, int) or nominal <= 0:
            raise HomeAssistantError("The purifier did not report its full filter life, so nothing was reset.")
        await self.coordinator.send({"filter_life": nominal})
