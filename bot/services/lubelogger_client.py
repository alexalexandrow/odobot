"""HTTP client for LubeLogger REST API."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import httpx
from pydantic import ValidationError

from bot.exceptions import (
    LubeLoggerApiError,
    LubeLoggerResponseError,
    LubeLoggerUnreachableError,
)
from bot.models.payloads import (
    GasRecordPayload,
    OdometerRecordPayload,
    RecordPayload,
    ServiceRecordPayload,
    complete_record,
    record_matches,
)
from bot.models.responses import ApiResponse, Vehicle

logger = logging.getLogger(__name__)


def _decode_api_response(response: httpx.Response) -> ApiResponse:
    """Decode a successful write response or classify it as unknown state."""
    try:
        data = response.json()
        result = ApiResponse.model_validate(data)
    except (ValueError, TypeError, ValidationError) as exc:
        logger.error("Invalid LubeLogger write response: error=%s", type(exc).__name__)
        raise LubeLoggerResponseError("LubeLogger returned an invalid write response") from exc
    if not result.success:
        raise LubeLoggerApiError(response.status_code, "Write rejected by LubeLogger")
    return result


def _decode_record_list(response: httpx.Response, path: str) -> list[dict[str, object]]:
    """Decode a list response and reject malformed remote data safely."""
    try:
        data = response.json()
    except (ValueError, TypeError) as exc:
        logger.error(
            "Invalid LubeLogger record response: path=%s error=%s",
            path,
            type(exc).__name__,
        )
        raise LubeLoggerResponseError("LubeLogger returned invalid record data") from exc

    if not isinstance(data, list) or any(not isinstance(record, Mapping) for record in data):
        logger.error("Invalid LubeLogger record response shape: path=%s", path)
        raise LubeLoggerResponseError("LubeLogger returned invalid record data")
    return [dict(record) for record in data]


class LubeLoggerClient:
    """Async HTTP client for LubeLogger API with shared connection pool."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: int = 60,
        *,
        username: str = "",
        password: str = "",
    ) -> None:
        if bool(username) != bool(password):
            raise ValueError("username and password must be set together")

        headers: dict[str, str] = {"culture-invariant": "true"}
        auth: httpx.BasicAuth | None = None
        if username and password:
            auth = httpx.BasicAuth(username, password)
        elif api_key:
            headers["x-api-key"] = api_key
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers=headers,
            auth=auth,
            timeout=timeout,
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, str | int] | None = None,
        json: dict[str, Any] | None = None,
    ) -> httpx.Response:
        """Execute an HTTP request with unified error handling.

        Raises:
            LubeLoggerUnreachableError: On connection or timeout errors.
            LubeLoggerApiError: On non-2xx responses.
        """
        try:
            response = await self._client.request(method, path, params=params, json=json)
        except httpx.RequestError as exc:
            logger.error(
                "LubeLogger unreachable: method=%s path=%s error=%s",
                method,
                path,
                type(exc).__name__,
            )
            raise LubeLoggerUnreachableError("Unable to connect to LubeLogger") from exc

        if not response.is_success:
            # Error pages can echo authentication headers and private vehicle data.
            logger.error(
                "LubeLogger API error: status=%d method=%s path=%s",
                response.status_code,
                method,
                path,
            )
            raise LubeLoggerApiError(response.status_code, "Response body [REDACTED]")

        return response

    async def add_gas_record(self, vehicle_id: int, record: GasRecordPayload) -> ApiResponse:
        """Add a gas record for the given vehicle.

        Args:
            vehicle_id: The LubeLogger vehicle ID.
            record: The gas record payload to submit.

        Returns:
            The API response indicating success.
        """
        response = await self._request(
            "POST",
            "/api/vehicle/gasrecords/add",
            params={"vehicleId": vehicle_id},
            json=record.model_dump(by_alias=True),
        )
        return _decode_api_response(response)

    async def add_service_record(
        self, vehicle_id: int, record: ServiceRecordPayload
    ) -> ApiResponse:
        """Add a service record for the given vehicle.

        Args:
            vehicle_id: The LubeLogger vehicle ID.
            record: The service record payload to submit.

        Returns:
            The API response indicating success.
        """
        response = await self._request(
            "POST",
            "/api/vehicle/servicerecords/add",
            params={"vehicleId": vehicle_id},
            json=record.model_dump(by_alias=True),
        )
        return _decode_api_response(response)

    async def add_odometer_record(
        self, vehicle_id: int, record: OdometerRecordPayload
    ) -> ApiResponse:
        """Add an odometer record for the given vehicle.

        Args:
            vehicle_id: The LubeLogger vehicle ID.
            record: The odometer record payload to submit.

        Returns:
            The API response indicating success.
        """
        response = await self._request(
            "POST",
            "/api/vehicle/odometerrecords/add",
            params={"vehicleId": vehicle_id},
            json=record.model_dump(by_alias=True),
        )
        return _decode_api_response(response)

    async def get_vehicles(self) -> list[Vehicle]:
        """Fetch all vehicles from LubeLogger.

        Returns:
            A list of Vehicle objects.
        """
        response = await self._request("GET", "/api/vehicles")
        return [Vehicle.model_validate(v) for v in response.json()]

    @staticmethod
    def _record_sort_key(record: dict[str, object]) -> tuple[str, int]:
        """Sort key prioritizing ISO date, then odometer value."""
        date_str = str(record.get("date", "")).strip().split("T")[0]
        odo_raw = str(record.get("odometer", "0")).strip().replace(",", ".")
        try:
            odo_val = int(float(odo_raw))
        except (ValueError, TypeError, OverflowError):
            odo_val = 0
        return (date_str, odo_val)

    async def get_latest_odometer(self, vehicle_id: int) -> dict[str, object] | None:
        """Fetch the latest odometer record for a vehicle.

        Args:
            vehicle_id: The LubeLogger vehicle ID.

        Returns:
            The latest odometer record as a dict, or None if no records exist.
        """
        records = await self._records(vehicle_id, "odometer")
        if not records:
            return None
        return max(records, key=self._record_sort_key)

    async def reminders(self, vehicle_id: int) -> list[dict[str, object]]:
        path = "/api/vehicle/reminders"
        response = await self._request("GET", path, params={"vehicleId": vehicle_id})
        return _decode_record_list(response, path)

    async def history(self, vehicle_id: int, kind: str) -> list[dict[str, object]]:
        endpoint = {
            "fuel": "gas",
            "service": "service",
            "odo": "odometer",
            "repair": "repair",
            "upgrade": "upgrade",
            "supply": "supply",
            "inspection": "inspection",
            "tax": "tax",
        }[kind]
        return await self._records(vehicle_id, endpoint)

    async def get_gas_records(self, vehicle_id: int) -> list[dict[str, object]]:
        """Fetch all gas records for a vehicle for reconciliation and display."""
        return await self._records(vehicle_id, "gas")

    async def _records(self, vehicle_id: int, kind: str) -> list[dict[str, object]]:
        path = f"/api/vehicle/{kind}records"
        response = await self._request("GET", path, params={"vehicleId": vehicle_id})
        return _decode_record_list(response, path)

    async def get_latest_gas_record(self, vehicle_id: int) -> dict[str, object] | None:
        """Fetch the latest gas record for a vehicle."""
        records = await self.get_gas_records(vehicle_id)
        if not records:
            return None
        return max(records, key=self._record_sort_key)

    async def gas_record_exists(self, vehicle_id: int, payload: GasRecordPayload) -> bool:
        """Check whether any remote gas record matches the payload fingerprint."""
        records = await self.get_gas_records(vehicle_id)
        return self._contains(records, payload)

    async def service_record_exists(self, vehicle_id: int, payload: ServiceRecordPayload) -> bool:
        return self._contains(await self._records(vehicle_id, "service"), payload)

    async def odometer_record_exists(self, vehicle_id: int, payload: OdometerRecordPayload) -> bool:
        return self._contains(await self._records(vehicle_id, "odometer"), payload)

    @staticmethod
    def _contains(records: list[dict[str, object]], payload: RecordPayload) -> bool:
        # A partial response cannot establish that the earlier write is absent.
        if any(record_matches(payload, record) for record in records):
            return True
        if any(not complete_record(payload, row) for row in records):
            raise LubeLoggerResponseError("Incomplete records during reconciliation")
        return False

    async def health_check(self) -> bool:
        """Check if LubeLogger is reachable.

        Returns:
            True if the API is reachable, False otherwise.
        """
        try:
            await self._request("GET", "/api/vehicles")
        except (LubeLoggerUnreachableError, LubeLoggerApiError):
            return False
        return True
