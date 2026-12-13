"""The base for every entity: the device it belongs to and where its value comes from."""

from __future__ import annotations

from typing import Any

from homeassistant.const import CONF_MAC
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import RabbitAirCoordinator
from .values import MODELS, firmware


class RabbitAirEntity(CoordinatorEntity[RabbitAirCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: RabbitAirCoordinator, description: EntityDescription | None = None) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        mac = dr.format_mac(entry.data[CONF_MAC])
        key = description.key if description else "fan"
        if description:
            self.entity_description = description
        self._attr_unique_id = f"{mac}_{key}"
        state, info = coordinator.state, coordinator.info
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)},
            connections={(dr.CONNECTION_NETWORK_MAC, mac)},
            manufacturer=MANUFACTURER,
            model=MODELS.get(state.get("model")),
            name="Rabbit Air",
            sw_version=firmware(state),
            hw_version=info.get("fv") or info.get("wifi"),
        )

    @property
    def state_data(self) -> dict[str, Any]:
        return self.coordinator.state

    def has(self, field: str) -> bool:
        """Whether this purifier reports a field at all; entities for others are not created."""
        return self.coordinator.state.get(field) is not None
