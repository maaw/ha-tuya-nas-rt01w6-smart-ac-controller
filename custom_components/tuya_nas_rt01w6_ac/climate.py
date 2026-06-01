"""Climate platform for the Tuya NAS-RT01W6 Smart AC Controller."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    DP_CURRENT_TEMP,
    DP_FAN,
    DP_HUMIDITY,
    DP_MODE,
    DP_POWER,
    DP_TARGET_TEMP,
    FAN_MODES,
    MAX_TEMP,
    MIN_TEMP,
    MODE_DP_TO_HA,
    MODE_HA_TO_DP,
)
from .coordinator import ACCoordinator

HVAC_MODES = [
    HVACMode.OFF,
    HVACMode.COOL,
    HVACMode.HEAT,
    HVACMode.AUTO,
    HVACMode.DRY,
    HVACMode.FAN_ONLY,
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the climate entity from a config entry."""
    coordinator: ACCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SmartACClimate(coordinator, entry)])


class SmartACClimate(CoordinatorEntity[ACCoordinator], ClimateEntity):
    """A NAS-RT01W6 AC controller exposed as a climate entity."""

    _attr_has_entity_name = True
    _attr_name = None
    _enable_turn_on_off_backwards_compatibility = False
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = HVAC_MODES
    _attr_fan_modes = FAN_MODES
    _attr_min_temp = MIN_TEMP
    _attr_max_temp = MAX_TEMP
    _attr_target_temperature_step = 1
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator: ACCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="NEO / Tuya",
            model="NAS-RT01W6",
        )

    @property
    def _dp(self) -> dict[str, Any]:
        return self.coordinator.data or {}

    @property
    def current_temperature(self) -> float | None:
        value = self._dp.get(DP_CURRENT_TEMP)
        return round(value / 10, 1) if value is not None else None

    @property
    def current_humidity(self) -> float | None:
        return self._dp.get(DP_HUMIDITY)

    @property
    def target_temperature(self) -> float | None:
        return self._dp.get(DP_TARGET_TEMP)

    @property
    def hvac_mode(self) -> HVACMode | None:
        if not self._dp.get(DP_POWER):
            return HVACMode.OFF
        return MODE_DP_TO_HA.get(self._dp.get(DP_MODE))

    @property
    def fan_mode(self) -> str | None:
        return self._dp.get(DP_FAN)

    async def async_set_temperature(self, **kwargs: Any) -> None:
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return
        await self._issue({DP_TARGET_TEMP: int(temperature)})

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        if hvac_mode == HVACMode.OFF:
            await self._issue({DP_POWER: False})
        else:
            await self._issue({DP_POWER: True, DP_MODE: MODE_HA_TO_DP[hvac_mode]})

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self._issue({DP_FAN: fan_mode})

    async def async_turn_on(self) -> None:
        await self._issue({DP_POWER: True})

    async def async_turn_off(self) -> None:
        await self._issue({DP_POWER: False})

    async def _issue(self, props: dict[str, Any]) -> None:
        await self.coordinator.api.async_issue_properties(props)
        await self.coordinator.async_request_refresh()
