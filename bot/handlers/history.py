"""Private history by vehicle and record type."""

from telegram import Update
from telegram.ext import ContextTypes

from bot.exceptions import BotError
from bot.handlers.access import active_vehicle, vehicle_profile
from bot.handlers.personal import labels
from bot.handlers.screens import show
from bot.i18n import get_text
from bot.regional import display_date, money, number
from bot.services.analytics import Entry, history
from bot.units import get_display_units


def line(row: Entry, lang: str = "en") -> str:
    units = row.units
    parts = [display_date(row.day, lang)]
    if row.mileage is not None:
        parts.append(f"{number(row.mileage, lang)} {units.distance}")
    if row.kind == "fuel" and row.volume is not None:
        parts.append(f"{number(row.volume, lang)} {units.volume}")
    if row.kind in ("service", "repair", "tax"):
        parts.append(" ".join(row.description.split())[:70])
    if row.cost is not None:
        parts.append(money(row.cost, units.currency, lang))
    return " · ".join(parts)


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user.id
    lang = await context.bot_data["config_store"].get_language(user)
    vehicle = await active_vehicle(context, user)
    args = context.args or ["fuel"]
    kind = args[0].lower()
    page = (
        int(args[1])
        if len(args) == 2 and args[1].isascii() and args[1].isdigit() and len(args[1]) <= 6
        else 1
        if len(args) == 1
        else 0
    )
    if not vehicle:
        text = get_text("no_vehicle", lang)
    elif kind not in ("fuel", "service", "odo", "repair", "tax") or page < 1:
        text = get_text("hist_use", lang)
    else:
        try:
            rows = await history(
                context.bot_data["lubelogger_client"],
                vehicle,
                kind,
                get_display_units(labels(context)),
            )
            selected = rows[::-1][(page - 1) * 8 : page * 8]
            title = get_text("hist_title", lang, vehicle=vehicle, page=page)
            profile = await vehicle_profile(context, vehicle)
            if profile:
                title = profile.label() + " · " + title.partition(" · ")[2]
            text = get_text("hist_" + kind, lang) + " · " + title + "\n"
            text += "\n".join(line(row, lang) for row in selected) or get_text("hist_empty", lang)
        except (ValueError, BotError):
            text = get_text("lubelogger_error", lang)
    await show(update, text, lang)
