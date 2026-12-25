"""Private, explicitly subscribed deliveries. One serialized job per bot."""

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from telegram.ext import ContextTypes

from bot.handlers.access import permitted, vehicle_profile
from bot.handlers.report import KINDS, summary
from bot.i18n import get_text
from bot.services.analytics import history, select_period
from bot.services.database import get_db
from bot.services.reminders import Reminder, reminders
from bot.units import get_display_units


class Subscriptions:
    def __init__(self, path: str) -> None:
        self.path = path

    async def all(self) -> list[tuple[int, int, dict]]:
        async with get_db(self.path) as db:
            rows = await db.execute_fetchall(
                "SELECT user_id, vehicle_id, options FROM notifications_v1"
            )
        result = []
        for user, vehicle, raw in rows:
            try:
                state = json.loads(raw)
                if not isinstance(state, dict) or not isinstance(state.get("until"), (int, float)):
                    raise ValueError
            except (TypeError, ValueError):
                logging.getLogger(__name__).warning("Skipping an invalid subscription")
                continue
            result.append((user, vehicle, state))
        return result

    async def save(self, user: int, vehicle: int, data: dict | None, previous: dict | None) -> bool:
        async with get_db(self.path) as db:
            key = (user, vehicle)
            if data is None:
                cursor = await db.execute(
                    "DELETE FROM notifications_v1 WHERE user_id=? AND vehicle_id=?", key
                )
            elif previous is None:
                cursor = await db.execute(
                    "INSERT OR IGNORE INTO notifications_v1 VALUES (?,?,?)",
                    (*key, json.dumps(data)),
                )
            else:
                cursor = await db.execute(
                    "UPDATE notifications_v1 SET options=? "
                    "WHERE user_id=? AND vehicle_id=? AND options=?",
                    (json.dumps(data), *key, json.dumps(previous)),
                )
            await db.commit()
            return cursor.rowcount == 1

    async def configure(self, user: int, vehicle: int, args: list[str], now: datetime) -> str:
        if args == ["off"]:
            await self.save(user, vehicle, None, None)
            return "notify_off"
        async with get_db(self.path) as db:
            rows = await db.execute_fetchall(
                "SELECT options FROM notifications_v1 WHERE user_id=? AND vehicle_id=?",
                (user, vehicle),
            )
        current = json.loads(rows[0][0]) if rows else None
        data = dict(current or {})
        if args == ["on"]:
            data["until"] = 0
        elif (
            current
            and len(args) == 2
            and args[0] in ("monthly", "outages")
            and args[1] in ("on", "off")
        ):
            data[args[0]] = args[1] == "on"
            if args == ["outages", "off"]:
                data.pop("down", None)
        elif current and args == ["quiet", "off"]:
            data.pop("quiet", None)
        elif (
            current
            and len(args) == 2
            and args[0] == "quiet"
            and re.fullmatch(r"([01][0-9]|2[0-3])-([01][0-9]|2[0-3])", args[1])
        ):
            start, end = map(int, args[1].split("-"))
            if start == end:
                return "notify_usage"
            data["quiet"] = [start, end]
        elif (
            len(args) == 2
            and args[0] == "snooze"
            and args[1].isascii()
            and args[1].isdigit()
            and len(args[1]) <= 3
            and 1 <= int(args[1]) <= 720
            and current
        ):
            data.update(until=now.timestamp() + 3600 * int(args[1]), seen={})
        else:
            return "notify_usage"
        if not await self.save(user, vehicle, data, current):
            return "notify_retry"
        return "notify_saved"


@dataclass
class Poll:
    """Share only raw server data within a single polling cycle."""

    down: bool | None = None
    items: dict[int, list[Reminder]] = field(default_factory=dict)


async def deliver(
    context: ContextTypes.DEFAULT_TYPE,
    user: int,
    vehicle: int,
    state: dict,
    now: datetime,
    poll: Poll | None = None,
) -> None:
    data = context.bot_data

    def allowed() -> bool:
        return user in data["allowed_user_ids"] and permitted(context, user, vehicle)

    if not allowed() or now.timestamp() < state["until"]:
        return
    store = data["config_store"]
    prefs = await store.preferences(user)
    local = now.astimezone(ZoneInfo(prefs.timezone or data["default_zone"]))
    lang = await store.get_language(user)
    units = prefs.labels(get_display_units(data))
    client = data["lubelogger_client"]
    subscriptions = data["subscriptions"]
    if "quiet" in state:
        start, end = state["quiet"]
        if (local.hour - start) % 24 < (end - start) % 24:
            return

    async def send(changed: dict, text: str) -> bool:
        nonlocal state
        profile = await vehicle_profile(context, vehicle)
        if profile:
            text = (profile.label() + "\n" + text)[:4096]
        if not allowed() or not await subscriptions.save(user, vehicle, changed, state):
            return False
        try:
            await context.bot.send_message(chat_id=user, text=text)
        except Exception:
            await subscriptions.save(user, vehicle, state, changed)
            raise
        state = changed
        return True

    poll = poll or Poll()
    if state.get("outages"):
        if poll.down is None:
            poll.down = not await client.health_check()
        down = poll.down
        if down != state.get("down", False):
            text = get_text("notify_down" if down else "notify_up", lang, vehicle=vehicle)
            if not await send({**state, "down": down}, text):
                return
        if down:
            return
    if vehicle not in poll.items:
        poll.items[vehicle] = await reminders(client, vehicle)
    items = poll.items[vehicle]
    seen = state.get("seen", {})
    for item in items:
        key = str(item.identifier)
        target = [item.deadline, item.mileage]
        if not item.due(local.date()) or seen.get(key) == target:
            continue
        changed = {**state, "seen": {**seen, key: target}}
        text = (
            get_text("rem_title", lang, vehicle=vehicle) + "\n● " + item.label(units.distance, lang)
        )
        if not await send(changed, text):
            return
        seen = state["seen"]

    month = (local.date().replace(day=1) - timedelta(days=1)).isoformat()[:7]
    if state.get("monthly") and state.get("last_month") != month:
        rows = []
        for kind in KINDS:
            rows.extend(await history(client, vehicle, kind, units))
        header = get_text("notify_month", lang, vehicle=vehicle, month=month)
        text = "\n".join([header, *summary(select_period(rows, month), lang)])
        await send({**state, "last_month": month}, text[:4096])


async def notify(context: ContextTypes.DEFAULT_TYPE) -> None:
    now = datetime.now(UTC)
    poll = Poll()
    for user, vehicle, state in await context.bot_data["subscriptions"].all():
        try:
            await deliver(context, user, vehicle, state, now, poll)
        except Exception:
            logging.getLogger(__name__).warning("Notification check failed, retrying next cycle")
