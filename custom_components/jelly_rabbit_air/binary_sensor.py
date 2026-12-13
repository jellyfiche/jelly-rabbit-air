"""Yes/no readings: filter due, pre-filter due, front panel, room light, idle, filter tag."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity, BinarySensorEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity


@dataclass(frozen=True, kw_only=True)
class RabbitAirBinary(BinarySensorEntityDescription):
    field: str


BINARY_SENSORS: tuple[RabbitAirBinary, ...] = (
    RabbitAirBinary(key="filter_replacement", translation_key="filter_replacement", field="filter_replacement"),
    RabbitAirBinary(key="pre_filter_cleaning", translation_key="pre_filter_cleaning", field="filter_cleaning"),
    RabbitAirBinary(
        key="front_panel", translation_key="front_panel", device_class=BinarySensorDeviceClass.OPENING, field="open"
    ),
    RabbitAirBinary(
        key="room_light", translation_key="room_light", device_class=BinarySensorDeviceClass.LIGHT, field="light_sensor"
    ),
    RabbitAirBinary(
        key="idle",
        translation_key="idle",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        field="idle",
    ),
    RabbitAirBinary(
        key="filter_tag",
        translation_key="filter_tag",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        field="tag_state",
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        RabbitAirBinaryEntity(coordinator, d) for d in BINARY_SENSORS if coordinator.state.get(d.field) is not None
    )


class RabbitAirBinaryEntity(RabbitAirEntity, BinarySensorEntity):
    entity_description: RabbitAirBinary

    @property
    def is_on(self) -> bool | None:
        value = self.state_data.get(self.entity_description.field)
        return None if value is None else bool(value)
