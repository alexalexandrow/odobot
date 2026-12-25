"""Private reports for permitted vehicles."""

import asyncio
from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes

from bot.exceptions import BotError
from bot.handlers.access import active_vehicle, permitted
from bot.handlers.personal import labels
from bot.handlers.screens import show
from bot.i18n import get_text
from bot.models.validators import record_today
from bot.regional import display_date, money, number
from bot.services.analytics import (
    Entry,
    consumption,
    expense_months,
    fuel_per_distance,
    history,
    monthly,
    parse_entry,
    period_key,
    select_period,
    totals,
    travelled_km,
)
from bot.services.analytics import number as parse_number
from bot.services.pdf import pdf_report
from bot.units import get_display_units

KINDS = ("fuel", "service")
COST_KINDS = (*KINDS, "repair", "upgrade", "supply", "tax", "inspection")


async def cost_lines(
    context: ContextTypes.DEFAULT_TYPE, vehicle: int, key: str, lang: str
) -> tuple[list[str], list[Entry]]:
    """Sum only visible ledger entries. Never infer a purchase date or exchange rate."""
    client = context.bot_data["lubelogger_client"]
    units = get_display_units(labels(context))
    unavailable = get_text("cost_unavailable", lang)
    lines = []
    amounts: dict[str, Decimal] = {}
    ledger: list[Entry] = []
    missing = 0

    def amount(value: Decimal, currency: str) -> str:
        return money(format(value, ".2f"), currency, lang, space=True)

    for kind in COST_KINDS:
        label = get_text("hist_" + kind, lang)
        try:
            records = await client.history(vehicle, kind)
        except (BotError, ValueError):
            lines.append(f"{label} · {unavailable}")
            continue
        entries = []
        for raw in records:
            if str(raw.get("vehicleId", vehicle)) != str(vehicle):
                continue
            try:
                entries.append(parse_entry(raw, kind, units))
            except ValueError:
                missing += 1
        rows = select_period(entries, key)
        ledger.extend(rows)
        missing += sum(row.cost is None for row in rows)
        for (_, currency), value in sorted(totals(rows).items()):
            lines.append(f"{label} · {amount(value, currency)}")
            amounts[currency] = amounts.get(currency, Decimal(0)) + value

    if missing:
        lines.append(f"{get_text('report_incomplete', lang)} · {number(missing, lang)}")
    if not lines:
        lines.append(get_text("report_empty", lang))
    for currency, value in sorted(amounts.items()):
        lines.append(f"{get_text('cost_total', lang)} · {amount(value, currency)}")

    combined = None
    purchase_date = ""
    if not key:
        try:
            profiles = await client.get_vehicles()
            profile = next((v for v in profiles if v.id == vehicle), None)
            price = parse_number(getattr(profile, "purchase_price", None))
            purchase_date = str(getattr(profile, "purchase_date", ""))
        except (BotError, ValueError):
            price = None
        purchase = get_text("cost_purchase", lang)
        if price:
            lines.append(f"{purchase} · {amount(price, units.currency)}")
            combined = amounts.get(units.currency, Decimal(0)) + price
            lines.append(f"{get_text('cost_combined', lang)} · {amount(combined, units.currency)}")
        else:
            lines.append(f"{purchase} · {unavailable}")
    if amounts or combined:
        try:
            odometers = select_period(await history(client, vehicle, "odo", units), key)
        except (ValueError, BotError):
            odometers = []
        distance = travelled_km(ledger + odometers)
        months = expense_months(
            key,
            purchase_date,
            min((row.day for row in ledger), default=record_today()),
            record_today(),
        )
        if combined:
            ownership = amount(combined / months, units.currency)
            lines.append(f"{get_text('cost_owner', lang)} ({months}) · {ownership}")
        for currency, value in sorted(amounts.items()):
            average = amount(value / months, currency)
            lines.append(f"{get_text('cost_month', lang)} ({months}) · {average}")
            rate = (
                money(f"{value / distance:.3f}", currency, lang, space=True)
                if distance
                else unavailable
            )
            km = f" ({number(f'{distance:.1f}', lang)} km)" if distance else ""
            lines.append(f"{get_text('cost_distance', lang, unit='km')}{km} · {rate}")
    lines.append(get_text("cost_note", lang))
    return lines, ledger


def summary(rows: list[Entry], lang: str) -> list[str]:
    parts = []
    for (kind, currency), value in sorted(totals(rows).items()):
        amount = money(format(value, ".2f"), currency, lang, space=True)
        parts.append(f"{get_text('hist_' + kind, lang)} · {amount}")
    missing = sum(r.cost is None for r in rows)
    if missing:
        parts.append(f"{get_text('report_incomplete', lang)} · {number(missing, lang)}")
    rates = consumption(rows)
    for unit, rate in rates.items():
        label = get_text("report_consumption", lang)
        parts.append(
            f"{label} · {number(format(rate, '.2f'), lang)} {unit.volume}/100 {unit.distance}"
        )
    if not rates and any(r.kind == "fuel" for r in rows):
        parts.append(get_text("report_gap", lang))
    for unit, rate in fuel_per_distance(rows).items():
        label = get_text("report_per_distance", lang)
        amount = money(format(rate, ".3f"), unit.currency, lang, space=True)
        parts.append(f"{label} · {amount}/{unit.distance}")
    return parts or [get_text("report_empty", lang)]


def chart(rows: list[Entry], lang: str) -> list[str]:
    parts = [get_text("report_chart", lang)]
    for (kind, currency), values in sorted(monthly(rows).items()):
        parts.append(f"{get_text('hist_' + kind, lang)} · {currency}")
        peak = max(values.values())
        for month, value in sorted(values.items()):
            length = max(1, round(value / peak * 12)) if value else 0
            amount = number(format(value, ".2f"), lang)
            parts.append(f"{display_date(month, lang)}  {'█' * length or '·'}  {amount}")
    return parts if len(parts) > 1 else [get_text("report_empty", lang)]


async def load_rows(context: ContextTypes.DEFAULT_TYPE, vehicle: int) -> list[Entry]:
    client = context.bot_data["lubelogger_client"]
    units = get_display_units(labels(context))
    groups = await asyncio.gather(*(history(client, vehicle, k, units) for k in KINDS))
    return sorted((r for group in groups for r in group), key=lambda r: r.day)


async def report_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user.id
    lang = await context.bot_data["config_store"].get_language(user)
    vehicle = await active_vehicle(context, user)
    if vehicle is None:
        await show(update, get_text("no_vehicle", lang), lang)
        return
    args = context.args or []
    vehicles = [vehicle]
    if args[:1] == ["compare"]:
        other = args[1] if len(args) > 1 else ""
        if (
            not other.isascii()
            or not other.isdigit()
            or len(other) > 18
            or int(other) <= 0
            or int(other) == vehicle
            or not permitted(context, user, int(other))
        ):
            await show(update, get_text("vehicle_not_found", lang), lang)
            return
        vehicles.append(int(other))
        args = args[2:]
    costs = args[:1] == ["costs"]
    if costs:
        args = args[1:]
    pdf = costs and args[:1] == ["pdf"]
    if pdf:
        args = args[1:]
    plot = not costs and args[:1] == ["chart"]
    key = period_key((args[1:] or [str(record_today().year)]) if plot else args)
    if key is None or (pdf and len(vehicles) > 1):
        await show(update, get_text("report_use", lang), lang)
        return
    try:
        sections = []
        for target in vehicles:
            title = get_text(
                "report_title", lang, vehicle=target, period=key or get_text("report_all", lang)
            )
            if costs:
                lines, ledger = await cost_lines(context, target, key, lang)
                if pdf:
                    data = await asyncio.to_thread(pdf_report, ledger, target, key, lang, lines)
                    await update.message.reply_document(
                        data, filename=f"costs-{target}-{key or 'all'}.pdf", protect_content=True
                    )
                    return
            else:
                rows = select_period(await load_rows(context, target), key)
                lines = chart(rows, lang) if plot else summary(rows, lang)
            sections.append("\n".join([title, *lines]))
        text = "\n\n".join(sections)
    except OverflowError:
        text = get_text("export_limit", lang)
    except (ValueError, BotError):
        text = get_text("lubelogger_error", lang)
    while len(text) > 2000:
        cut = text.rfind("\n", 0, 2000)
        if cut < 1:
            cut = 2000
        await update.message.reply_text(text[:cut])
        text = text[cut:].lstrip("\n")
    await show(update, text, lang)
