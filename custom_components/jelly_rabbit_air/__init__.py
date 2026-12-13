"""Rabbit Air air purifiers, over the local network."""

from __future__ import annotations

from rabbitair import UdpClient

from homeassistant.components import zeroconf
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_HOST, Platform
from homeassistant.core import HomeAssistant

from .coordinator import RabbitAirConfigEntry, RabbitAirCoordinator

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.FAN,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
]


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry) -> bool:
    zeroconf_instance = await zeroconf.async_get_async_instance(hass)
    client = UdpClient(entry.data[CONF_HOST], entry.data[CONF_ACCESS_TOKEN], zeroconf=zeroconf_instance)
    coordinator = RabbitAirCoordinator(hass, entry, client)
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        client.__exit__(None, None, None)
        raise
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        entry.runtime_data.client.__exit__(None, None, None)  # closes the socket
    return unloaded
