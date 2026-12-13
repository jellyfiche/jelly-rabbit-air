"""Setup: the purifier's address and its user key from the Rabbit Air app."""

from __future__ import annotations

import logging
from typing import Any

from rabbitair import UdpClient
import voluptuous as vol

from homeassistant.components import zeroconf
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_HOST, CONF_MAC
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .const import DOMAIN

FIELD_KEY = "user_key"  # the form field; saved in the entry as CONF_ACCESS_TOKEN

_LOGGER = logging.getLogger(__name__)


class RabbitAirConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    _host: str | None = None

    async def _mac(self, host: str, token: str) -> str:
        zeroconf_instance = await zeroconf.async_get_async_instance(self.hass)
        with UdpClient(host, token, zeroconf=zeroconf_instance) as client:
            return (await client.get_info()).mac

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[FIELD_KEY].strip()
            try:
                mac = await self._mac(host, token)
            except ValueError:
                errors["base"] = "invalid_user_key"  # not 32 hex characters, or the answer could not be read
            except TimeoutError:
                errors["base"] = "timeout_connect"  # wrong address, or a wrong key (the purifier stays silent)
            except OSError:
                errors["base"] = "invalid_host"
            except Exception:
                _LOGGER.exception("Unexpected error while reaching the purifier")
                errors["base"] = "unknown"
            else:
                data = {CONF_HOST: host, CONF_ACCESS_TOKEN: token, CONF_MAC: mac}
                await self.async_set_unique_id(dr.format_mac(mac))
                self._abort_if_unique_id_configured(updates=data)
                return self.async_create_entry(title="Rabbit Air", data=data)
        user_input = user_input or {}
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=user_input.get(CONF_HOST, self._host or "")): str,
                vol.Required(FIELD_KEY, default=user_input.get(FIELD_KEY, "")): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the address or the key of a purifier that is already set up."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            # The saved key is never shown in the form: an empty field keeps it.
            token = user_input.get(FIELD_KEY, "").strip() or entry.data[CONF_ACCESS_TOKEN]
            try:
                mac = await self._mac(host, token)
            except ValueError:
                errors["base"] = "invalid_user_key"
            except TimeoutError:
                errors["base"] = "timeout_connect"
            except OSError:
                errors["base"] = "invalid_host"
            except Exception:
                _LOGGER.exception("Unexpected error while reaching the purifier")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(dr.format_mac(mac))
                self._abort_if_unique_id_mismatch(reason="another_device")
                return self.async_update_reload_and_abort(
                    entry, data={CONF_HOST: host, CONF_ACCESS_TOKEN: token, CONF_MAC: mac}
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=entry.data[CONF_HOST]): str,
                vol.Optional(FIELD_KEY): str,
            }
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> ConfigFlowResult:
        """A purifier announced itself. Its IP address is kept, not its .local name, which Home
        Assistant cannot look up from another network segment."""
        mac = dr.format_mac(discovery_info.properties["id"])
        await self.async_set_unique_id(mac)
        self._host = str(discovery_info.ip_address)
        self._abort_if_unique_id_configured(updates={CONF_HOST: self._host})
        return await self.async_step_user()
