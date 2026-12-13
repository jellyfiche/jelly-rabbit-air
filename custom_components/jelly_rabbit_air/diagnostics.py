"""Diagnostics: the raw fields the purifier sends, with the key, address, name and ids removed."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .coordinator import RabbitAirConfigEntry

TO_REDACT = {"access_token", "host", "mac", "name", "tag_uid", "unique_id", "title"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: RabbitAirConfigEntry) -> dict[str, Any]:
    coordinator = entry.runtime_data
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "state": async_redact_data(coordinator.state, TO_REDACT),
        "info": async_redact_data(coordinator.info, TO_REDACT),
        "last_update_success": coordinator.last_update_success,
    }
