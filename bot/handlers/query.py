"""Handlers for data consultation commands: /last, /status, /queue."""

from __future__ import annotations

import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from bot.exceptions import LubeLoggerApiError, LubeLoggerResponseError, LubeLoggerUnreachableError
from bot.handlers.access import active_vehicle
from bot.handlers.personal import labels
from bot.handlers.screens import show
from bot.i18n import get_text, get_text_with_units
from bot.services.config_store import ConfigStore
from bot.services.lubelogger_client import LubeLoggerClient
from bot.services.queue_service import QueueService

logger = logging.getLogger(__name__)


async def last_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /last <type> and show the latest record of that type."""
    config_store: ConfigStore = context.bot_data["config_store"]
    user_id = update.effective_user.id
    lang = await config_store.get_language(user_id)
    vehicle_id = await active_vehicle(context, user_id)

    if vehicle_id is None:
        await show(update, get_text("no_vehicle", lang), lang)
        return

    args = context.args
    if not args:
        await show(update, get_text("usage_last", lang), lang)
        return

    text = await latest_record(context, lang, vehicle_id, args[0].lower())
    await show(update, text, lang)


async def latest_record(
    context: ContextTypes.DEFAULT_TYPE, lang: str, vehicle_id: int, subcommand: str
) -> str:
    client: LubeLoggerClient = context.bot_data["lubelogger_client"]
    try:
        if subcommand == "fuel":
            record = await client.get_latest_gas_record(vehicle_id)
            if record:
                missed_value = record.get("missedFuelUp", False)
                if isinstance(missed_value, str):
                    missed_value = missed_value.strip().lower() == "true"
                missed_text = get_text("last_fuel_missed", lang) if missed_value else ""
                return get_text_with_units(
                    labels(context),
                    "last_fuel",
                    lang,
                    date=record.get("date", "N/A"),
                    liters=record.get("fuelConsumed", "N/A"),
                    cost=record.get("cost", "N/A"),
                    odometer=record.get("odometer", "N/A"),
                    missed=missed_text,
                )
            else:
                return get_text("last_fuel_empty", lang)
        elif subcommand == "odo":
            record = await client.get_latest_odometer(vehicle_id)
            if record:
                return get_text_with_units(
                    labels(context),
                    "last_odo",
                    lang,
                    date=record.get("date", "N/A"),
                    odometer=record.get("odometer", "N/A"),
                )
            else:
                return get_text("last_odo_empty", lang)
        else:
            return get_text("usage_last", lang)
    except LubeLoggerUnreachableError:
        return get_text("lubelogger_unreachable", lang)
    except (LubeLoggerApiError, LubeLoggerResponseError):
        return get_text("lubelogger_error", lang)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status — check LubeLogger connectivity and queue status."""
    config_store: ConfigStore = context.bot_data["config_store"]
    client: LubeLoggerClient = context.bot_data["lubelogger_client"]
    queue_service: QueueService = context.bot_data["queue_service"]
    user_id = update.effective_user.id
    lang = await config_store.get_language(user_id)

    reachable = await client.health_check()
    pending_counts = await queue_service.get_pending_count(user_id)
    total_pending = sum(pending_counts.values())

    status_msg = get_text("status_ok", lang) if reachable else get_text("status_offline", lang)
    queue_msg = (
        get_text("queue_status", lang, pending_count=total_pending)
        if total_pending > 0
        else get_text("queue_empty", lang)
    )
    failed = await queue_service.get_failed_count(user_id)
    if failed:
        queue_msg += "\n" + get_text("queue_review", lang, count=failed)
    await show(update, f"{status_msg}\n{queue_msg}", lang)


async def queue_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /queue — display pending record count and types."""
    config_store: ConfigStore = context.bot_data["config_store"]
    queue_service: QueueService = context.bot_data["queue_service"]
    user_id = update.effective_user.id
    lang = await config_store.get_language(user_id)

    pending_counts = await queue_service.get_pending_count(user_id)
    total_pending = sum(pending_counts.values())
    lines = [
        get_text("queue_status", lang, pending_count=total_pending)
        if total_pending
        else get_text("queue_empty", lang)
    ]
    for record_type, count in sorted(pending_counts.items()):
        lines.append(f"  • {record_type}: {count}")
    failed = await queue_service.get_failed_count(user_id)
    if failed:
        lines.append(get_text("queue_review", lang, count=failed))
    await show(update, "\n".join(lines), lang)


async def vehicle_card(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    store: ConfigStore = context.bot_data["config_store"]
    client: LubeLoggerClient = context.bot_data["lubelogger_client"]
    user = update.effective_user.id
    lang = await store.get_language(user)
    vehicle_id = await active_vehicle(context, user)
    choose = InlineKeyboardMarkup(
        [[InlineKeyboardButton(get_text("menu_vehicle", lang), callback_data="menu:vehicle")]]
    )
    if vehicle_id is None:
        await show(update, get_text("no_vehicle", lang), lang, choose)
        return
    try:
        vehicles = await client.get_vehicles()
    except LubeLoggerUnreachableError:
        text = (
            get_text("card_title", lang, name=f"#{vehicle_id}")
            + "\n"
            + get_text("lubelogger_unreachable", lang)
        )
    except (LubeLoggerApiError, LubeLoggerResponseError, ValueError, TypeError):
        await show(update, get_text("lubelogger_error", lang), lang, choose)
        return
    else:
        vehicle = next((v for v in vehicles if v.id == vehicle_id), None)
        if vehicle is None:
            await show(update, get_text("vehicle_not_found", lang), lang, choose)
            return
        history = await asyncio.gather(
            *(latest_record(context, lang, vehicle_id, kind) for kind in ("odo", "fuel"))
        )
        text = "\n\n".join(
            [
                get_text(
                    "card_title",
                    lang,
                    name=vehicle.label(update.effective_chat.type == ChatType.PRIVATE),
                ),
                *history,
            ]
        )
    actions = [
        InlineKeyboardButton(
            get_text("add_" + kind, lang), callback_data=f"add:{kind}:{vehicle_id}"
        )
        for kind in ("fuel", "service", "odo")
    ]
    await show(update, text, lang, InlineKeyboardMarkup([actions, *choose.inline_keyboard]))
