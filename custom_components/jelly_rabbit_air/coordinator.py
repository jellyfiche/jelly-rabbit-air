"""Reads the purifier every 10 seconds and sends it settings.

The purifier never pushes changes, so everything is a read. Its state is kept as the raw fields it
sends, so a field this code has no name for is still there for diagnostics.
"""

from __future__ import annotations

from datetime import timedelta
import logging
import time
from typing import Any

from rabbitair import Client

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)

STATE_SECONDS = 10
INFO_SECONDS = 300  # signal strength and run times change slowly
SETTLE_SECONDS = 2.0  # the purifier's own cycle is one second; read again once it has applied a change

type RabbitAirConfigEntry = ConfigEntry[RabbitAirCoordinator]


class RabbitAirCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """data = {"state": the raw state fields, "info": the raw device information}."""

    config_entry: RabbitAirConfigEntry

    def __init__(self, hass: HomeAssistant, entry: RabbitAirConfigEntry, client: Client) -> None:
        self.client = client
        self._info: dict[str, Any] = {}
        self._info_at = 0.0
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name="Rabbit Air",
            update_interval=timedelta(seconds=STATE_SECONDS),
            request_refresh_debouncer=Debouncer(hass, _LOGGER, cooldown=SETTLE_SECONDS, immediate=False),
        )

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        try:
            state = (await self.client.command({"cmd": 4})).get("data") or {}
            if not self._info or time.monotonic() - self._info_at > INFO_SECONDS:
                try:
                    self._info = (await self.client.command({"cmd": 255})).get("data") or {}
                    self._info_at = time.monotonic()
                except Exception as err:  # the state is what matters; keep the last information
                    _LOGGER.debug("Device information not read: %s", err)
        except Exception as err:
            raise UpdateFailed(f"The purifier did not answer: {type(err).__name__}") from err
        return {"state": state, "info": self._info}

    @property
    def state(self) -> dict[str, Any]:
        return (self.data or {}).get("state", {})

    @property
    def info(self) -> dict[str, Any]:
        return (self.data or {}).get("info", {})

    async def send(self, settings: dict[str, Any]) -> None:
        """Send settings, show them at once, then read the purifier again to see what it did."""
        try:
            await self.client.command({"cmd": 4, "data": settings})
        except Exception as err:
            raise HomeAssistantError(
                f"The purifier did not accept the change ({type(err).__name__}). "
                "Check that it is plugged in and on the network, then try again."
            ) from err
        if self.data:
            self.async_set_updated_data({"state": {**self.state, **settings}, "info": self.info})
        await self.async_request_refresh()
