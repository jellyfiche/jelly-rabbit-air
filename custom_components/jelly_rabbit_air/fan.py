"""The purifier itself: power, Auto or Manual (Pollen where the model has it), and five speeds."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry, RabbitAirCoordinator
from .entity import RabbitAirEntity
from .values import MODE_AUTO, MODE_MANUAL, MODE_POLLEN, PRESETS, percentage_to_speed, reverse, speed_to_percentage

A3 = 3


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([RabbitAirFan(entry.runtime_data)])


class RabbitAirFan(RabbitAirEntity, FanEntity):
    _attr_name = None  # the device's main entity
    _attr_translation_key = "purifier"
    _attr_speed_count = 5
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.PRESET_MODE
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator: RabbitAirCoordinator) -> None:
        super().__init__(coordinator)
        modes = [MODE_AUTO, MODE_MANUAL]
        if coordinator.state.get("model") != A3:  # the A3 ignores Pollen (tested 2026-12-13)
            modes.append(MODE_POLLEN)
        self._attr_preset_modes = [PRESETS[m] for m in modes]

    @property
    def is_on(self) -> bool | None:
        return self.state_data.get("power")

    @property
    def percentage(self) -> int | None:
        return speed_to_percentage(self.state_data)

    @property
    def preset_mode(self) -> str | None:
        if not self.state_data.get("power"):
            return None
        return PRESETS.get(self.state_data.get("mode"))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self.coordinator.send({"power": True, "mode": reverse(PRESETS, preset_mode)})

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage <= 0:
            await self.coordinator.send({"power": False})
            return
        # A speed only holds in Manual, so asking for one switches to Manual.
        await self.coordinator.send({"power": True, "mode": MODE_MANUAL, "speed": percentage_to_speed(percentage)})

    async def async_turn_on(self, percentage: int | None = None, preset_mode: str | None = None, **kwargs: Any) -> None:
        settings: dict[str, Any] = {"power": True}
        if preset_mode is not None:
            settings["mode"] = reverse(PRESETS, preset_mode)
        if percentage is not None and percentage > 0:
            settings["mode"] = MODE_MANUAL
            settings["speed"] = percentage_to_speed(percentage)
        await self.coordinator.send(settings)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.send({"power": False})
