"""The shut-off timer: minutes until the purifier turns itself off. 0 means no timer."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberEntityDescription, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity
from .values import TIMER_MAX_MINUTES, TIMER_OFF, TIMER_ON

TIMER = NumberEntityDescription(
    key="shut_off_timer",
    translation_key="shut_off_timer",
    device_class=NumberDeviceClass.DURATION,
    native_unit_of_measurement=UnitOfTime.MINUTES,
    native_min_value=0,
    native_max_value=TIMER_MAX_MINUTES,
    native_step=1,
    mode=NumberMode.BOX,
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    if coordinator.state.get("timer") is not None and coordinator.state.get("timer_mode") is not None:
        async_add_entities([ShutOffTimer(coordinator, TIMER)])


class ShutOffTimer(RabbitAirEntity, NumberEntity):
    @property
    def native_value(self) -> float | None:
        if self.state_data.get("timer_mode") != TIMER_ON:
            return 0
        return self.state_data.get("timer")

    async def async_set_native_value(self, value: float) -> None:
        minutes = int(value)
        if minutes <= 0:
            await self.coordinator.send({"timer_mode": TIMER_OFF, "timer": 0})
        else:
            await self.coordinator.send({"timer_mode": TIMER_ON, "timer": minutes})
