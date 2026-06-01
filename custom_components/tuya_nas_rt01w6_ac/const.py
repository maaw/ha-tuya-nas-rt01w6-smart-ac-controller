"""Constants for the Tuya NAS-RT01W6 Smart AC Controller integration."""

from __future__ import annotations

DOMAIN = "tuya_nas_rt01w6_ac"

CONF_ACCESS_ID = "access_id"
CONF_ACCESS_SECRET = "access_secret"
CONF_REGION = "region"
CONF_DEVICE_ID = "device_id"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL = 30  # seconds

# Tuya OpenAPI data-center endpoints.
REGION_ENDPOINTS = {
    "us": "https://openapi.tuyaus.com",
    "us-e": "https://openapi-ueaz.tuyaus.com",
    "eu": "https://openapi.tuyaeu.com",
    "eu-w": "https://openapi-weaz.tuyaeu.com",
    "cn": "https://openapi.tuyacn.com",
    "in": "https://openapi.tuyain.com",
}

# Data-point codes exposed by the controller's thing model.
DP_POWER = "infared_switch"        # bool
DP_MODE = "mode"                   # enum
DP_TARGET_TEMP = "target_temp"     # value, °C, no scale
DP_FAN = "fan_level"               # enum
DP_CURRENT_TEMP = "temp_current"   # value, ×10 °C
DP_HUMIDITY = "humidity_current"   # value, %

# Tuya enum <-> Home Assistant hvac mode.
MODE_DP_TO_HA = {
    "cold": "cool",
    "warm": "heat",
    "auto": "auto",
    "air": "fan_only",
    "dehumidify": "dry",
}
MODE_HA_TO_DP = {v: k for k, v in MODE_DP_TO_HA.items()}

FAN_MODES = ["auto", "low", "middle", "high"]

MIN_TEMP = 16
MAX_TEMP = 30
