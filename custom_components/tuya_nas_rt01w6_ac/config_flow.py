"""Config flow for the Tuya NAS-RT01W6 Smart AC Controller integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TuyaApiError, TuyaCloudAC
from .const import (
    CONF_ACCESS_ID,
    CONF_ACCESS_SECRET,
    CONF_DEVICE_ID,
    CONF_REGION,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    REGION_ENDPOINTS,
)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ACCESS_ID): str,
        vol.Required(CONF_ACCESS_SECRET): str,
        vol.Required(CONF_REGION, default="us"): vol.In(sorted(REGION_ENDPOINTS)),
        vol.Required(CONF_DEVICE_ID): str,
    }
)


class TuyaACConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_DEVICE_ID])
            self._abort_if_unique_id_configured()

            api = TuyaCloudAC(
                session=async_get_clientsession(self.hass),
                access_id=user_input[CONF_ACCESS_ID].strip(),
                access_secret=user_input[CONF_ACCESS_SECRET].strip(),
                base=REGION_ENDPOINTS[user_input[CONF_REGION]],
                device_id=user_input[CONF_DEVICE_ID].strip(),
            )
            try:
                await api.async_validate()
            except TuyaApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="Smart AC Controller", data=user_input
                )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return TuyaACOptionsFlow()


class TuyaACOptionsFlow(OptionsFlow):
    """Allow changing the poll interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        schema = vol.Schema(
            {
                vol.Required(CONF_SCAN_INTERVAL, default=current): vol.All(
                    int, vol.Range(min=10, max=600)
                )
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
