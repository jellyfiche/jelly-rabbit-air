"""Choices: air sensor sensitivity and the mood light."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity
from .values import MOOD_LIGHT, SENSITIVITY, lookup, reverse


@dataclass(frozen=True, kw_only=True)
class RabbitAirSelect(SelectEntityDescription):
    field: str
    table: dict[int, str]


SELECTS: tuple[RabbitAirSelect, ...] = (
    RabbitAirSelect(key="sensitivity", translation_key="sensitivity", entity_category=EntityCategory.CONFIG, field="sensitivity", table=SENSITIVITY, options=list(SENSITIVITY.values())),
    RabbitAirSelect(key="mood_light", translation_key="mood_light", field="moodlight", table=MOOD_LIGHT, options=list(MOOD_LIGHT.values())),
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    async_add_entities(RabbitAirSelectEntity(coordinator, d) for d in SELECTS if coordinator.state.get(d.field) is not None)


class RabbitAirSelectEntity(RabbitAirEntity, SelectEntity):
    entity_description: RabbitAirSelect

    @property
    def current_option(self) -> str | None:
        return lookup(self.entity_description.table, self.state_data.get(self.entity_description.field))

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.send({self.entity_description.field: reverse(self.entity_description.table, option)})
