"""On/off settings: display lights, button beep, child lock, ionizer, light sensor, filter alerts,
and the hourly schedule."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity
from .values import TIMER_OFF, TIMER_SCHEDULE


@dataclass(frozen=True, kw_only=True)
class RabbitAirSwitch(SwitchEntityDescription):
    field: str
    on: Any = True
    off: Any = False


SWITCHES: tuple[RabbitAirSwitch, ...] = (
    # "all_light_off" is the purifier's name for it, but 1 is lights on and 0 is lights off (A3).
    RabbitAirSwitch(key="display_lights", translation_key="display_lights", entity_category=EntityCategory.CONFIG, field="all_light_off", on=1, off=0),
    RabbitAirSwitch(key="button_beep", translation_key="button_beep", entity_category=EntityCategory.CONFIG, field="buzzer"),
    RabbitAirSwitch(key="child_lock", translation_key="child_lock", entity_category=EntityCategory.CONFIG, field="lock"),
    RabbitAirSwitch(key="ionizer", translation_key="ionizer", field="ionizer"),
    RabbitAirSwitch(key="light_sensor", translation_key="light_sensor", entity_category=EntityCategory.CONFIG, field="lsens_ctl"),
    RabbitAirSwitch(key="filter_alerts", translation_key="filter_alerts", entity_category=EntityCategory.CONFIG, field="filter_ctl"),
    # With the schedule on, an hour marked 0 turns the purifier off (seen 2026-12-13).
    RabbitAirSwitch(key="hourly_schedule", translation_key="hourly_schedule", entity_category=EntityCategory.CONFIG, field="timer_mode", on=TIMER_SCHEDULE, off=TIMER_OFF),
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    async_add_entities(RabbitAirSwitchEntity(coordinator, d) for d in SWITCHES if coordinator.state.get(d.field) is not None)


class RabbitAirSwitchEntity(RabbitAirEntity, SwitchEntity):
    entity_description: RabbitAirSwitch

    @property
    def is_on(self) -> bool | None:
        value = self.state_data.get(self.entity_description.field)
        if value is None:
            return None
        return value == self.entity_description.on

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.send({self.entity_description.field: self.entity_description.on})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.send({self.entity_description.field: self.entity_description.off})
