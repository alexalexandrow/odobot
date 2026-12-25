"""Vehicle selection handler — inline keyboard for picking the active vehicle."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes, filters

from bot.exceptions import LubeLoggerApiError, LubeLoggerUnreachableError
from bot.handlers.access import permitted
from bot.handlers.screens import selector, show
from bot.i18n import get_text
from bot.services.config_store import ConfigStore
from bot.services.lubelogger_client import LubeLoggerClient


async def vehicle_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /vehicle and show available vehicles as an inline keyboard."""
    client: LubeLoggerClient = context.bot_data["lubelogger_client"]
    config_store: ConfigStore = context.bot_data["config_store"]
    user_id = update.effective_user.id
    lang = await config_store.get_language(user_id)

    try:
        vehicles = await client.get_vehicles()
    except LubeLoggerUnreachableError:
        await show(update, get_text("lubelogger_unreachable", lang), lang)
        return
    except LubeLoggerApiError:
        await show(update, get_text("lubelogger_error", lang), lang)
        return

    vehicles = [v for v in vehicles if permitted(context, user_id, v.id)]
    if not vehicles:
        await show(update, get_text("no_vehicles", lang), lang)
        return

    keyboard = [
        [
            InlineKeyboardButton(
                v.label(update.effective_chat.type == ChatType.PRIVATE),
                callback_data=f"vehicle:{v.id}",
            )
        ]
        for v in vehicles
    ]
    await selector(
        update,
        context,
        get_text("vehicle_prompt", lang),
        lang,
        keyboard=InlineKeyboardMarkup(keyboard),
    )


async def vehicle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard callback for vehicle selection."""
    query = update.callback_query
    user_id = update.effective_user.id
    allowed_ids = context.bot_data.get("allowed_user_ids")
    if not allowed_ids or user_id not in allowed_ids:
        await query.answer()
        return

    await query.answer()
    callback_data = (query.data or "").removeprefix("group:")
    vehicle_id = int(callback_data.split(":", 1)[1])

    config_store: ConfigStore = context.bot_data["config_store"]
    lang = await config_store.get_language(user_id)
    client: LubeLoggerClient = context.bot_data["lubelogger_client"]

    if not permitted(context, user_id, vehicle_id):
        await show(update, get_text("vehicle_not_found", lang), lang, edit=True)
        return
    try:
        vehicles = await client.get_vehicles()
    except LubeLoggerUnreachableError:
        # The button came from a previously valid list; retain selection offline.
        vehicle_name = f"Vehicle #{vehicle_id}"
    except LubeLoggerApiError:
        await show(update, get_text("lubelogger_error", lang), lang, back="vehicle", edit=True)
        return
    else:
        selected_vehicle = next((vehicle for vehicle in vehicles if vehicle.id == vehicle_id), None)
        if selected_vehicle is None:
            await show(update, get_text("vehicle_not_found", lang), lang, back="vehicle", edit=True)
            return
        vehicle_name = selected_vehicle.label(update.effective_chat.type == ChatType.PRIVATE)

    await config_store.set_active_vehicle(user_id, vehicle_id)
    await show(
        update,
        get_text("vehicle_selected", lang, vehicle_name=vehicle_name),
        lang,
        back="vehicle",
        edit=True,
    )


def get_vehicle_handlers(
    auth_filter: filters.BaseFilter | None = None,
) -> tuple[CommandHandler, CallbackQueryHandler]:
    """Return the command and callback handlers for vehicle selection."""
    return (
        CommandHandler("vehicle", vehicle_command, filters=auth_filter),
        CallbackQueryHandler(vehicle_callback, pattern=r"^(?:group:)?vehicle:[1-9]\d*$"),
    )
