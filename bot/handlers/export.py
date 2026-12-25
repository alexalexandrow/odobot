"""Private in-memory history exports."""

import asyncio
import csv
from decimal import Decimal
from io import StringIO

from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from bot.exceptions import BotError
from bot.handlers.access import active_vehicle, vehicle_profile
from bot.handlers.report import load_rows, summary
from bot.i18n import get_text
from bot.services.analytics import Entry, period_key, select_period
from bot.services.pdf import pdf_report


def cell(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return format(value, "f")
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")):
        return "'" + text
    return text


def csv_file(rows: list[Entry]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output, quoting=csv.QUOTE_ALL)
    writer.writerow(
        [
            "date",
            "kind",
            "odometer",
            "distanceUnit",
            "fuelConsumed",
            "volumeUnit",
            "cost",
            "currency",
            "description",
            "isFillToFull",
            "missedFuelUp",
        ]
    )
    for row in rows:
        unit = row.units
        fuel = row.kind == "fuel"
        writer.writerow(
            map(
                cell,
                [
                    row.day,
                    row.kind,
                    row.mileage,
                    unit.distance,
                    row.volume,
                    unit.volume if fuel else "",
                    row.cost,
                    unit.currency,
                    row.description,
                    row.full if fuel else None,
                    row.missed if fuel else None,
                ],
            )
        )
        if output.tell() > 8_000_000:
            raise OverflowError
    return output.getvalue().encode("utf-8-sig")


async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat.type != ChatType.PRIVATE:
        return
    user = update.effective_user.id
    lang = await context.bot_data["config_store"].get_language(user)
    vehicle = await active_vehicle(context, user)
    args = context.args or []
    key = period_key(args[1:])
    if not vehicle:
        await update.message.reply_text(get_text("no_vehicle", lang))
        return
    if key is None or not args or args[0] not in ("csv", "pdf"):
        await update.message.reply_text(get_text("export_use", lang))
        return
    try:
        rows = select_period(await load_rows(context, vehicle), key)
        if not rows:
            await update.message.reply_text(get_text("report_empty", lang))
            return
        if args[0] == "pdf":
            data = await asyncio.to_thread(
                pdf_report,
                rows,
                vehicle,
                key,
                lang,
                summary(rows, lang),
                await vehicle_profile(context, vehicle),
            )
        else:
            data = csv_file(rows)
        await update.message.reply_document(
            data, filename=f"vehicle-{vehicle}-{key or 'all'}.{args[0]}", protect_content=True
        )
    except OverflowError:
        await update.message.reply_text(get_text("export_limit", lang))
    except (ValueError, BotError):
        await update.message.reply_text(get_text("lubelogger_error", lang))
