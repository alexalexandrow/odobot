"""Read-only, unit-aware vehicle data."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from bot.services.lubelogger_client import LubeLoggerClient
from bot.units import DisplayUnits


def number(value: object) -> Decimal | None:
    try:
        n = Decimal(str(value).strip().replace(",", "."))
        if n.is_finite() and 0 <= n < 10**16 and n.as_tuple().exponent >= -12:
            return n
    except InvalidOperation:
        pass
    return None


@dataclass(frozen=True)
class Entry:
    day: date
    kind: str
    units: DisplayUnits
    mileage: Decimal | None
    cost: Decimal | None
    volume: Decimal | None
    description: str
    full: bool
    missed: bool


def parse_entry(raw: dict[str, object], kind: str, defaults: DisplayUnits) -> Entry:
    def label(key: str, default: str) -> str:
        value = str(raw.get(key) or default).strip()
        if not value or len(value) > 16 or not value.isprintable():
            raise ValueError("Invalid unit")
        return value

    units = DisplayUnits(
        label("distanceUnit", defaults.distance),
        label("volumeUnit", defaults.volume),
        label("currency", defaults.currency),
    )
    return Entry(
        date.fromisoformat(str(raw.get("date", "")).split("T")[0]),
        kind,
        units,
        number(raw.get("odometer")),
        number(raw.get("cost")),
        number(raw.get("fuelConsumed")),
        str(raw.get("description") or ""),
        str(raw.get("isFillToFull", False)).lower() in ("true", "1"),
        str(raw.get("missedFuelUp", False)).lower() not in ("false", "0"),
    )


async def history(
    client: LubeLoggerClient, vehicle: int, kind: str, defaults: DisplayUnits
) -> list[Entry]:
    records = await client.history(vehicle, kind)
    entries = [
        parse_entry(row, kind, defaults)
        for row in records
        if str(row.get("vehicleId", vehicle)) == str(vehicle)
    ]
    return sorted(entries, key=lambda r: (r.day, r.mileage or 0))


def totals(rows: list[Entry]) -> dict[tuple[str, str], Decimal]:
    result: dict[tuple[str, str], Decimal] = {}
    for r in rows:
        if r.cost is not None:
            key = r.kind, r.units.currency
            result[key] = result.get(key, Decimal(0)) + r.cost
    return result


@dataclass(frozen=True)
class Interval:
    units: DisplayUnits
    distance: Decimal
    volume: Decimal
    cost: Decimal | None


def intervals(rows: list[Entry]) -> list[Interval]:
    """Close each interval on a full tank. Never bridge a gap or counter reset."""
    result = []
    start: Entry | None = None
    last = Decimal(0)
    volume = Decimal(0)
    cost: Decimal | None = Decimal(0)
    for row in rows:
        if row.kind != "fuel":
            continue
        if row.mileage is None:
            start = None
            continue
        if (
            row.missed
            or row.mileage < last
            or not row.volume
            or (start and row.units != start.units)
        ):
            start = None
        last = row.mileage
        if start is not None and start.mileage is not None and row.volume:
            volume += row.volume
            cost = cost + row.cost if cost is not None and row.cost is not None else None
            if row.full and row.mileage > start.mileage:
                result.append(Interval(row.units, row.mileage - start.mileage, volume, cost))
        if row.full:
            start = row
            volume = Decimal(0)
            cost = Decimal(0)
    return result


def consumption(rows: list[Entry]) -> dict[DisplayUnits, Decimal]:
    groups: dict[DisplayUnits, tuple[Decimal, Decimal]] = {}
    for segment in intervals(rows):
        quantity, distance = groups.get(segment.units, (Decimal(0), Decimal(0)))
        groups[segment.units] = (quantity + segment.volume, distance + segment.distance)
    return {u: 100 * q / d for u, (q, d) in groups.items()}


def fuel_per_distance(rows: list[Entry]) -> dict[DisplayUnits, Decimal]:
    groups: dict[DisplayUnits, tuple[Decimal, Decimal]] = {}
    for segment in intervals(rows):
        if segment.cost is None:
            continue
        amount, distance = groups.get(segment.units, (Decimal(0), Decimal(0)))
        groups[segment.units] = (amount + segment.cost, distance + segment.distance)
    return {u: c / d for u, (c, d) in groups.items()}


def period_key(args: list[str]) -> str | None:
    if not args:
        return ""
    if len(args) != 1:
        return None
    key = args[0]
    if len(key) == 4 and key.isascii() and key.isdigit() and int(key) > 0:
        return key
    try:
        if len(key) == 7 and date.fromisoformat(key + "-01").isoformat()[:7] == key:
            return key
    except ValueError:
        pass
    return None


def select_period(rows: list[Entry], key: str) -> list[Entry]:
    return [r for r in rows if r.day.isoformat().startswith(key)]


def monthly(rows: list[Entry]) -> dict[tuple[str, str], dict[str, Decimal]]:
    groups: dict[tuple[str, str], dict[str, Decimal]] = {}
    for row in rows:
        if row.cost is not None:
            series = groups.setdefault((row.kind, row.units.currency), {})
            month = row.day.isoformat()[:7]
            series[month] = series.get(month, Decimal(0)) + row.cost
    return groups


def expense_months(key: str, purchase: str, first: date, today: date) -> int:
    """Count calendar months including the current partial month and idle months."""
    if key:
        if len(key) == 7:
            return 1
        return today.month if key == str(today.year) else 12
    try:
        start = date.fromisoformat(purchase.split("T")[0])
    except ValueError:
        start = first
    start = min(start, first)
    return max(1, (today.year - start.year) * 12 + today.month - start.month + 1)


def travelled_km(rows: list[Entry]) -> Decimal | None:
    readings = sorted((r.day, r.mileage, r.units.distance) for r in rows if r.mileage is not None)
    if len(readings) < 2:
        return None
    unit = readings[0][2]
    if any(u != unit for _, _, u in readings) or unit not in ("km", "mi"):
        return None
    if any(b[1] < a[1] for a, b in zip(readings, readings[1:], strict=False)):
        return None
    distance = readings[-1][1] - readings[0][1]
    return distance * (Decimal("1.609344") if unit == "mi" else 1) or None


def monthly_expenses(rows: list[Entry]) -> dict[tuple[str, str], dict[str, Decimal]]:
    result: dict[tuple[str, str], dict[str, Decimal]] = {}
    for (_, currency), values in monthly(rows).items():
        series = result.setdefault(("total", currency), {})
        for month, value in values.items():
            series[month] = series.get(month, Decimal(0)) + value
    return result
