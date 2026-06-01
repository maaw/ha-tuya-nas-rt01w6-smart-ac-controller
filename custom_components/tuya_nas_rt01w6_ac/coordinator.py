"""Data update coordinator polling the controller's data points."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import TuyaApiError, TuyaCloudAC
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class ACCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the Tuya cloud shadow for the AC controller's state."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: TuyaCloudAC,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api
        self.entry = entry

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.api.async_get_properties()
        except TuyaApiError as err:
            raise UpdateFailed(str(err)) from err
