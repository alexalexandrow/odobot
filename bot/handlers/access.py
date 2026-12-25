"""Resolve a vehicle only within the operator's per-user allowlist."""

from telegram.ext import ContextTypes

from bot.exceptions import BotError
from bot.models.responses import Vehicle


def permitted(context: ContextTypes.DEFAULT_TYPE, user: int, vehicle: int | None) -> bool:
    access = context.bot_data.get("vehicle_access", {})
    return vehicle is not None and (not access or vehicle in access.get(user, ()))


async def active_vehicle(context: ContextTypes.DEFAULT_TYPE, user: int) -> int | None:
    vehicle = await context.bot_data["config_store"].get_active_vehicle(user)
    return vehicle if permitted(context, user, vehicle) else None


async def vehicle_profile(context: ContextTypes.DEFAULT_TYPE, vehicle: int) -> Vehicle | None:
    """Resolve an already authorized ID without making reports depend on profile access."""
    try:
        profiles = await context.bot_data["lubelogger_client"].get_vehicles()
        return next((v for v in profiles if v.id == vehicle), None)
    except (BotError, ValueError):
        return None
