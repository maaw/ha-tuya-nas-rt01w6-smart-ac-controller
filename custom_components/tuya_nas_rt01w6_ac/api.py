"""Async Tuya Cloud client for the thing-shadow data-point API."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any

import aiohttp

_EMPTY_BODY_HASH = hashlib.sha256(b"").hexdigest()
_TOKEN_REFRESH_MARGIN = 60  # seconds before expiry to refresh


class TuyaApiError(Exception):
    """Raised when the Tuya cloud returns an error or auth fails."""


class TuyaCloudAC:
    """Minimal Tuya OpenAPI client scoped to one AC controller device."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        access_id: str,
        access_secret: str,
        base: str,
        device_id: str,
    ) -> None:
        self._session = session
        self._access_id = access_id
        self._access_secret = access_secret
        self._base = base.rstrip("/")
        self._device_id = device_id
        self._token: str | None = None
        self._token_expires_at: float = 0.0

    # -- signing ---------------------------------------------------------

    def _sign(self, method: str, path: str, token: str | None, body: str) -> tuple[str, str]:
        t = str(int(time.time() * 1000))
        body_hash = hashlib.sha256(body.encode()).hexdigest() if body else _EMPTY_BODY_HASH
        string_to_sign = f"{method}\n{body_hash}\n\n{path}"
        msg = self._access_id + (token or "") + t + string_to_sign
        sign = hmac.new(
            self._access_secret.encode(), msg.encode(), hashlib.sha256
        ).hexdigest().upper()
        return t, sign

    async def _request(
        self, method: str, path: str, *, token: str | None = None, body: str = ""
    ) -> dict[str, Any]:
        t, sign = self._sign(method, path, token, body)
        headers = {
            "client_id": self._access_id,
            "sign": sign,
            "t": t,
            "sign_method": "HMAC-SHA256",
            "Content-Type": "application/json",
        }
        if token:
            headers["access_token"] = token
        try:
            async with self._session.request(
                method,
                self._base + path,
                data=body.encode() if body else None,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=20),
            ) as resp:
                data = await resp.json()
        except aiohttp.ClientError as err:
            raise TuyaApiError(f"HTTP error talking to Tuya: {err}") from err

        if not data.get("success", False):
            raise TuyaApiError(
                f"Tuya API error {data.get('code')}: {data.get('msg')} (path={path})"
            )
        return data

    # -- auth ------------------------------------------------------------

    async def _ensure_token(self) -> str:
        if self._token and time.time() < self._token_expires_at - _TOKEN_REFRESH_MARGIN:
            return self._token
        data = await self._request("GET", "/v1.0/token?grant_type=1")
        result = data["result"]
        self._token = result["access_token"]
        self._token_expires_at = time.time() + int(result.get("expire_time", 7200))
        return self._token

    # -- public API ------------------------------------------------------

    async def async_validate(self) -> None:
        """Validate credentials + device by fetching shadow properties."""
        await self.async_get_properties()

    async def async_get_properties(self) -> dict[str, Any]:
        """Return {dp_code: value} for the device."""
        token = await self._ensure_token()
        data = await self._request(
            "GET",
            f"/v2.0/cloud/thing/{self._device_id}/shadow/properties",
            token=token,
        )
        return {p["code"]: p["value"] for p in data["result"]["properties"]}

    async def async_issue_properties(self, props: dict[str, Any]) -> None:
        """Write data points to the device (updates LCD + emits IR)."""
        token = await self._ensure_token()
        body = json.dumps({"properties": json.dumps(props)})
        await self._request(
            "POST",
            f"/v2.0/cloud/thing/{self._device_id}/shadow/properties/issue",
            token=token,
            body=body,
        )
