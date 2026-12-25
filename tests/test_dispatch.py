"""Exercise Telegram routing with real updates and a local Bot API transport."""

import json
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import pytest
from telegram import Update
from telegram.ext import Application, CallbackContext
from telegram.request import BaseRequest, RequestData

from bot.config import BotConfig
from bot.handlers.personal import PersonalApplication
from bot.languages import SUPPORTED_LANGUAGES
from bot.main import register_handlers
from bot.models.preferences import Preferences
from bot.regional import number
from bot.services.config_store import ConfigStore

BOT = {"id": 100, "is_bot": True, "first_name": "Log", "username": "log_bot"}
USER = {"id": 10, "is_bot": False, "first_name": "Test"}


class TelegramStub(BaseRequest):
    read_timeout = 5

    def __init__(self) -> None:
        self.last_message_id = 0
        self.sent: list[dict[str, Any]] = []
        self.errors: list[Exception] = []

    async def initialize(self) -> None:
        pass

    async def shutdown(self) -> None:
        pass

    async def do_request(
        self, url: str, method: str, request_data: RequestData | None = None, **kwargs: object
    ) -> tuple[int, bytes]:
        params = request_data.parameters if request_data else {}
        endpoint = url.rsplit("/", 1)[1]
        result: Any = True
        if endpoint == "getMe":
            result = BOT
        elif endpoint in ("sendMessage", "editMessageText", "sendDocument"):
            self.sent.append(params)
            self.last_message_id = params.get("message_id", len(self.sent))
            result = {
                "message_id": self.last_message_id,
                "chat": {
                    "type": "private" if params["chat_id"] > 0 else "supergroup",
                    "id": params["chat_id"],
                },
                "date": 1,
                "from": BOT,
                "text": params.get("text", ""),
            }
        else:
            assert endpoint == "answerCallbackQuery"
        return 200, json.dumps({"ok": True, "result": result}).encode()


@pytest.fixture
async def app() -> AsyncIterator[Application]:
    transport = TelegramStub()
    app = (
        Application.builder()
        .application_class(PersonalApplication)
        .token("100:test")
        .request(transport)
        .build()
    )
    config = BotConfig(
        telegram_bot_token="100:test",
        lubelogger_url="http://test",
        allowed_user_ids=[10, 11],
        _env_file=None,
    )
    register_handlers(app, config)
    store = AsyncMock()
    store.get_language.return_value = "en"
    store.get_active_vehicle.return_value = 5
    app.bot_data.update(
        config_store=store,
        allowed_user_ids=[10, 11],
        lubelogger_client=AsyncMock(),
        queue_service=AsyncMock(),
    )

    async def capture(update: object, context: CallbackContext) -> None:
        transport.errors.append(context.error)

    app.add_error_handler(capture)
    async with app:
        yield app
    assert not transport.errors


async def send(
    app: Application,
    text: str,
    *,
    button: bool = False,
    chat: int = 10,
    user: int = 10,
    message_id: int | None = None,
) -> dict[str, Any]:
    transport = app.bot.request
    sender = {**USER, "id": user}
    message = {
        "message_id": message_id if message_id is not None else transport.last_message_id,
        "chat": {"type": "private" if chat > 0 else "supergroup", "id": chat},
        "date": 1,
        "from": sender,
        "text": text,
    }
    data: dict[str, Any] = {"update_id": 1}
    if button:
        data["callback_query"] = {
            "id": "1",
            "from": sender,
            "chat_instance": "a",
            "message": {**message, "from": BOT},
            "data": text,
        }
    else:
        if text.startswith("/"):
            message["entities"] = [
                {"type": "bot_command", "offset": 0, "length": len(text.split()[0])}
            ]
        data["message"] = message
    await app.process_update(Update.de_json(data, app.bot))
    if transport.errors:
        raise transport.errors[0]
    return transport.sent[-1]


@pytest.mark.parametrize("exit_action", ["menu:cancel", "menu:home", "/cancel", "/start"])
async def test_switch_and_exit(app: Application, exit_action: str) -> None:
    await send(app, "/fuel")
    await send(app, "fuel_date_today", button=True)
    assert "fuel_date" in app.user_data[10]
    await send(app, "/service")
    assert "fuel_date" not in app.user_data[10]
    await send(app, "100")
    assert "service_odometer" in app.user_data[10]
    await send(app, exit_action, button=not exit_action.startswith("/"))
    assert not app.user_data[10]
    before = len(app.bot.request.sent)
    await send(app, "Oil change")
    assert len(app.bot.request.sent) == before


async def test_vehicle_card_preserves_partial_history(app: Application) -> None:
    from bot.exceptions import LubeLoggerUnreachableError
    from bot.models.responses import Vehicle

    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5, make="A & B")]
    client.get_latest_odometer.return_value = {"odometer": 32005, "date": "2026-02-01"}
    client.get_latest_gas_record.return_value = None
    card = await send(app, "menu:card", button=True)
    assert all(value in card["text"] for value in ("A & B", "32005", "No fuel records"))
    client.get_latest_gas_record.side_effect = LubeLoggerUnreachableError()
    card = await send(app, "menu:card", button=True)
    assert "32005" in card["text"]
    client.get_vehicles.side_effect = LubeLoggerUnreachableError()
    assert "#5" in (await send(app, "menu:card", button=True))["text"]


@pytest.mark.parametrize("vehicle", [None, 99])
async def test_missing_vehicle_skips_history(app: Application, vehicle: int | None) -> None:
    app.bot_data["config_store"].get_active_vehicle.return_value = vehicle
    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = []
    card = await send(app, "menu:card", button=True)
    assert "menu:vehicle" in str(card["reply_markup"])
    client.get_latest_odometer.assert_not_awaited()
    client.get_latest_gas_record.assert_not_awaited()


@pytest.mark.parametrize(
    ("kind", "field"),
    [
        ("odo", "odo_vehicle_override"),
        ("service", "service_vehicle_id"),
        ("fuel", "fuel_vehicle_id"),
    ],
)
async def test_quick_entry_and_back(app: Application, kind: str, field: str) -> None:
    from bot.models.responses import Vehicle

    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5)]
    client.get_latest_gas_record.return_value = None
    client.get_latest_odometer.return_value = None
    card = await send(app, "menu:card", button=True)
    data = f"add:{kind}:5"
    assert data in str(card["reply_markup"])
    prompt = await send(app, data, button=True)
    assert app.user_data[10][field] == 5
    assert "menu:card" in str(prompt["reply_markup"])
    await send(app, "menu:card", button=True)
    assert not app.user_data[10]


async def test_quick_action_from_previous_vehicle(app: Application) -> None:
    result = await send(app, "add:odo:4", button=True)
    assert "changed" in result["text"]
    assert not app.user_data[10]


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
async def test_all_help_examples_are_read_only(app: Application, lang: str) -> None:
    from bot.command_catalog import COMMAND_CATALOG
    from bot.i18n import get_text

    app.bot_data["config_store"].get_language.return_value = lang
    page = await send(app, "/help")
    for spec in COMMAND_CATALOG:
        data = "menu:example:" + spec.name
        assert data in str(page["reply_markup"])
        example = await send(app, data, button=True)
        assert f"<code>/{spec.name}" in example["text"]
        assert "help_hint_" not in example["text"]
        assert get_text("menu_back", lang) in str(example["reply_markup"])
        page = await send(app, "menu:help", button=True)
    assert not app.user_data[10]
    assert not app.bot_data["lubelogger_client"].mock_calls


@pytest.mark.parametrize(("command", "action"), [("lang", "lang:it"), ("vehicle", "vehicle:5")])
async def test_group_selector_owner_chat_message_and_replay(
    app: Application, command: str, action: str
) -> None:
    from bot.models.responses import Vehicle

    app.bot_data["lubelogger_client"].get_vehicles.return_value = [Vehicle(id=5)]
    store = app.bot_data["config_store"]
    page = await send(app, f"/{command}@log_bot", chat=-101)
    data = "group:" + action
    assert data in str(page["reply_markup"])
    for user, chat, msg, value in [
        (11, -101, 1, data),
        (10, -102, 1, data),
        (10, -101, 2, data),
        (10, -101, 1, action),
        (10, 10, 1, data),
        (10, -101, 1, "group:vehicle:8"),
        (10, -101, 1, "menu:card"),
        (10, -101, 1, "add:fuel:5"),
    ]:
        await send(app, value, button=True, chat=chat, user=user, message_id=msg)
    store.set_language.assert_not_awaited()
    store.set_active_vehicle.assert_not_awaited()
    assert len(app.bot.request.sent) == 1
    for _ in range(2):
        await send(app, data, button=True, chat=-101, message_id=1)
    if command == "lang":
        store.set_language.assert_awaited_once_with(10, "it")
    else:
        store.set_active_vehicle.assert_awaited_once_with(10, 5)
    assert len(app.bot.request.sent) == 2


async def test_group_selector_timeout(app: Application, monkeypatch: pytest.MonkeyPatch) -> None:
    await send(app, "/lang@log_bot", chat=-123)
    monkeypatch.setattr("bot.middleware.group_guard.monotonic", lambda: float("inf"))
    await send(app, "group:lang:it", button=True, chat=-123)
    app.bot_data["config_store"].set_language.assert_not_awaited()


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
@pytest.mark.parametrize(
    ("command", "kind", "args"),
    [
        ("fuel", "gas", "45200 42.5 78.90"),
        ("service", "service", '45200 "Oil change" 89.00'),
        ("odo", "odometer", "45200"),
    ],
)
@pytest.mark.parametrize("guided", [True, False], ids=["private-guided", "group-one-line"])
async def test_offline_round_trip(
    app: Application, tmp_path: Path, lang: str, command: str, kind: str, args: str, guided: bool
) -> None:
    """Persist real Telegram submissions, reopen SQLite, retry and notify once."""
    from bot.exceptions import LubeLoggerUnreachableError
    from bot.i18n import get_text
    from bot.main import retry_queue_job
    from bot.services.config_store import ConfigStore
    from bot.services.database import init_db
    from bot.services.queue_service import QueueService

    path = str(tmp_path / "bot.db")
    await init_db(path)
    store = ConfigStore(path)
    await store.set_active_vehicle(10, 5)
    await store.set_language(10, lang)
    app.bot_data.update(config_store=store, queue_service=QueueService(path))
    client = app.bot_data["lubelogger_client"]
    write = getattr(client, f"add_{kind}_record")
    exists = getattr(client, f"{kind}_record_exists")
    write.side_effect = LubeLoggerUnreachableError()
    exists.side_effect = LubeLoggerUnreachableError()
    if guided:
        await send(app, "/start")
        await send(app, "add:" + command + ":5", button=True)
        if command == "fuel":
            await send(app, "fuel_date_today", button=True)
        reply = await send(app, "45200")
        if command == "service":
            await send(app, "Oil change")
            reply = await send(app, "89.00")
        if command == "fuel":
            await send(app, "42.5")
            await send(app, "78.90")
            if lang != "en":
                await send(app, get_text("fuel_yes_button", lang).split()[-1].lower())
                reply = await send(app, get_text("fuel_no_button", lang).split()[-1].lower())
            else:
                await send(app, "fuel_full_tank_yes", button=True)
                reply = await send(app, "fuel_missed_no", button=True)
    else:
        await send(app, "/start")
        reply = await send(app, f"/{command}@log_bot {args}", chat=-1001)
    if guided:
        write.assert_not_awaited()
        reply = await confirm(app)
    assert reply["text"] == get_text(("fuel" if kind == "gas" else kind) + "_queued", lang)
    assert not app.user_data[10]
    write.assert_awaited_once()
    vehicle, payload = write.await_args.args
    assert vehicle == 5 and int(payload.odometer) == 45200
    if kind == "gas":
        assert (
            payload.fuel_consumed == 42.5 and payload.is_fill_to_full and not payload.missed_fuel_up
        )
    if kind == "service":
        assert payload.description == "Oil change"
    queue = QueueService(path)
    app.bot_data.update(config_store=ConfigStore(path), queue_service=queue)
    (item,) = await queue.get_pending()
    assert (item.user_id, item.vehicle_id, item.record_type) == (10, 5, kind)
    await store.set_active_vehicle(10, 9)
    exists.side_effect = None
    exists.return_value = False
    write.reset_mock(side_effect=True)
    before = len(app.bot.request.sent)
    await retry_queue_job(CallbackContext(app))
    await retry_queue_job(CallbackContext(app))
    write.assert_awaited_once_with(5, payload)
    assert await queue.get_pending() == []
    (notification,) = app.bot.request.sent[before:]
    assert notification["chat_id"] == 10
    assert notification["text"] == get_text("queue_synced", lang)


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
async def test_real_menu_to_online_record_and_stale_prompt(app: Application, lang: str) -> None:
    from bot.i18n import get_text
    from bot.models.responses import Vehicle

    app.bot_data["config_store"].get_language.return_value = lang
    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5, make="Test")]
    client.get_latest_odometer.return_value = None
    client.get_latest_gas_record.return_value = None

    async def tap(label: str) -> dict[str, Any]:
        markup = app.bot.request.sent[-1]["reply_markup"]
        if isinstance(markup, str):
            markup = json.loads(markup)
        (action,) = [
            b["callback_data"]
            for row in markup["inline_keyboard"]
            for b in row
            if b["text"] == get_text(label, lang)
        ]
        return await send(app, action, button=True)

    await send(app, "/start")
    await tap("menu_card")
    await tap("add_fuel")
    first = app.bot.request.last_message_id
    await tap("menu_cancel")
    await send(app, "/fuel")
    await send(app, "fuel_date_today", button=True, message_id=first)
    assert "fuel_date" not in app.user_data[10]
    await tap("menu_home")
    await tap("menu_card")
    await tap("add_odo")
    response = await send(app, "45900")
    assert number(45900, lang) in response["text"]
    await tap("review_save")
    client.add_odometer_record.assert_awaited_once()
    client.add_gas_record.assert_not_awaited()
    app.bot_data["queue_service"].enqueue.assert_not_awaited()
    assert not app.user_data[10]


async def confirm(app: Application, action: str = "save") -> dict[str, Any]:
    draft, message_id = app.user_data[10]["review"]
    return await send(app, f"review:{draft.token}:{action}", button=True, message_id=message_id)


async def test_review_scope_and_replay(app: Application) -> None:
    await send(app, "/odo 123")
    draft, message_id = app.user_data[10]["review"]
    data = f"review:{draft.token}:save"
    write = app.bot_data["lubelogger_client"].add_odometer_record
    await send(app, data, button=True, user=11, chat=11)
    await send(app, data, button=True, message_id=999)
    write.assert_not_awaited()
    await confirm(app)
    await send(app, data, button=True, message_id=message_id)
    write.assert_awaited_once()
    await send(app, "/odo 124")
    await confirm(app, "cancel")
    write.assert_awaited_once()
    assert not app.user_data[10]


async def test_edit_validation_and_old_confirmation(app: Application) -> None:
    await send(app, "/fuel 120 10 30")
    draft, mid = app.user_data[10]["review"]
    await confirm(app, "edit:liters")
    await send(app, "-1")
    assert app.user_data[10]["editing"] == "liters"
    await send(app, "12,5")
    await send(app, f"review:{draft.token}:save", button=True, message_id=mid)
    await confirm(app, "edit:is_fill_to_full")
    await confirm(app, "edit:date")
    await send(app, "2099-01-01")
    await send(app, "2024-01-01")
    write = app.bot_data["lubelogger_client"].add_gas_record
    write.assert_not_awaited()
    await confirm(app)
    write.assert_awaited_once()
    vehicle, payload = write.await_args.args
    assert vehicle == 5 and payload.fuel_consumed == 12.5 and payload.cost == 30
    assert not payload.is_fill_to_full and payload.date == "2024-01-01"


async def test_lower_mileage_permits_historical_record(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.get_latest_odometer.return_value = {"odometer": "1200.0"}
    review = await send(app, "/odo 40")
    assert "1200 km" in review["text"]
    await confirm(app, "edit:date")
    await send(app, "2024-01-01")
    await confirm(app)
    assert client.add_odometer_record.await_args.args[1].date == "2024-01-01"
    review = await send(app, "/odo 1500")
    assert "1200 km" not in review["text"]


async def test_duplicate_warning_scope(app: Application, tmp_path: Path) -> None:
    from bot.services.database import init_db
    from bot.services.queue_service import QueueService

    path = str(tmp_path / "db")
    await init_db(path)
    queue = app.bot_data["queue_service"] = QueueService(path)
    client = app.bot_data["lubelogger_client"]
    client.odometer_record_exists.return_value = True
    assert "already exists" in (await send(app, "/odo 123"))["text"]
    client.odometer_record_exists.return_value = False
    payload = app.user_data[10]["review"][0].payload().model_dump_json()
    await queue.enqueue(11, 5, "odometer", payload)
    await queue.enqueue(10, 6, "odometer", payload)
    assert "already" not in (await send(app, "/odo 123"))["text"]
    await queue.enqueue(10, 5, "odometer", payload)
    assert "already in your queue" in (await send(app, "/odo 123"))["text"]
    await confirm(app, "cancel")
    client.add_odometer_record.assert_not_awaited()


@pytest.mark.parametrize("kind", ["fuel", "service", "odo"])
async def test_mileage_requires_opt_in(app: Application, kind: str) -> None:
    client = app.bot_data["lubelogger_client"]
    client.get_latest_odometer.return_value = {"odometer": 199}
    question = await send(app, "/" + kind + " --vehicle 8")
    if kind == "fuel":
        question = await send(app, "fuel_date_today", button=True)
    assert "199 km" in question["text"]
    client.get_latest_odometer.assert_awaited_with(8)
    await send(app, "=")
    if kind == "odo":
        assert app.user_data[10]["review"][0].record().odometer == 199
    else:
        assert int(app.user_data[10][kind + "_odometer"]) == 199
    await send(app, "/cancel")
    assert not app.user_data[10]


async def test_partial_one_line(app: Application) -> None:
    await send(app, "/fuel 123 12 23 --missed --partial --vehicle 8")
    await confirm(app)
    vehicle, payload = app.bot_data["lubelogger_client"].add_gas_record.await_args.args
    assert vehicle == 8 and payload.missed_fuel_up and not payload.is_fill_to_full


async def test_resume_guided_then_review_across_restarts(app: Application, tmp_path: Path) -> None:
    from bot.services.config_store import ConfigStore
    from bot.services.database import init_db

    path = str(tmp_path / "bot.db")
    await init_db(path)
    store = app.bot_data["config_store"] = ConfigStore(path)
    await store.set_active_vehicle(10, 8)
    await send(app, "/service")
    await send(app, "1234")
    await send(app, "Oil change")
    assert await store.get_draft(11) is None
    app.user_data[10].clear()
    app.bot_data["config_store"] = ConfigStore(path)
    await send(app, "/resume")
    assert app.user_data[10]["service_description"] == "Oil change"
    await send(app, "45")
    old, mid = app.user_data[10]["review"]
    app.user_data[10].clear()
    await send(app, "/resume")
    await send(app, f"review:{old.token}:save", button=True, message_id=mid)
    write = app.bot_data["lubelogger_client"].add_service_record
    write.assert_not_awaited()
    await confirm(app)
    assert await store.get_draft(10) is None
    await send(app, "/resume")
    write.assert_awaited_once()
    assert write.await_args.args[0] == 8


async def test_cancel_removes_persisted_draft(app: Application, tmp_path: Path) -> None:
    from bot.services.config_store import ConfigStore
    from bot.services.database import init_db

    path = str(tmp_path / "bot.db")
    await init_db(path)
    store = app.bot_data["config_store"] = ConfigStore(path)
    await send(app, "/fuel --vehicle 8")
    await send(app, "fuel_date_today", button=True)
    await send(app, "1200")
    await send(app, "/resume")
    assert app.user_data[10]["fuel_odometer"] == 1200
    await send(app, "/cancel")
    assert await store.get_draft(10) is None


@pytest.mark.parametrize("uncertain", [True, False])
async def test_correction_after_submission_is_read_only(app: Application, uncertain: bool) -> None:
    from bot.exceptions import LubeLoggerUnreachableError

    client = app.bot_data["lubelogger_client"]
    client.odometer_record_exists.return_value = False
    await send(app, "/odo 123")
    draft, mid = app.user_data[10]["review"]
    if uncertain:
        client.add_odometer_record.side_effect = LubeLoggerUnreachableError()
        client.odometer_record_exists.return_value = True
    saved = await confirm(app)
    assert "vehicle #5" in saved["text"] and draft.record().date in saved["text"]
    assert not saved.get("reply_markup")
    before = list(client.mock_calls)
    for action in ("edit:odometer", "cancel", "save"):
        await send(app, f"review:{draft.token}:{action}", button=True, message_id=mid)
    await send(app, "/cancel")
    assert client.mock_calls == before
    app.bot_data["queue_service"].enqueue.assert_not_awaited()


async def settings_store(app: Application, tmp_path: Path) -> ConfigStore:
    from bot.services.database import init_db

    path = str(tmp_path / "data.db")
    await init_db(path)
    store = app.bot_data["config_store"] = ConfigStore(path)
    await store.set_active_vehicle(10, 5)
    return store


async def test_settings_reset_private_only(app: Application, tmp_path: Path) -> None:
    store = await settings_store(app, tmp_path)
    await store.save_preferences(10, Preferences(distance="mi"))
    page = await send(app, "/settings")
    assert "mi /" in page["text"]
    await send(app, "/settings@log_bot", chat=-101)
    assert len(app.bot.request.sent) == 1
    await send(app, "menu:pref:reset", button=True)
    assert (await store.preferences(10)).distance == "mi"
    await send(app, "menu:pref:reset_yes", button=True)
    assert await store.preferences(10) == Preferences()
    assert await store.get_active_vehicle(10) == 5


async def test_favorite_and_active_are_independent(app: Application, tmp_path: Path) -> None:
    from bot.models.responses import Vehicle

    store = await settings_store(app, tmp_path)
    await send(app, "/settings")
    await send(app, "menu:pref:pin:5", button=True)
    await store.set_active_vehicle(10, 9)
    assert (await store.preferences(10)).favorite_vehicle == 5
    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = []
    await send(app, "menu:pref:use:5", button=True)
    assert await store.get_active_vehicle(10) == 9
    client.get_vehicles.return_value = [Vehicle(id=5)]
    await send(app, "menu:pref:use:5", button=True)
    assert await store.get_active_vehicle(10) == 5
    await send(app, "menu:pref:clear", button=True)
    assert (await store.preferences(10)).favorite_vehicle is None


async def test_unit_labels_isolated_between_users(app: Application, tmp_path: Path) -> None:
    store = await settings_store(app, tmp_path)
    await store.set_active_vehicle(11, 7)
    await send(app, "/settings")
    for field in ("distance", "volume", "currency"):
        for _ in range(2):
            await send(app, "menu:pref:unit:" + field, button=True)
    app.bot_data["config_store"] = ConfigStore(str(tmp_path / "data.db"))
    first = await send(app, "/fuel 30 5 10")
    assert all(value in first["text"] for value in ("30 mi", "5.0 gal", "$2.000/gal"))
    second = await send(app, "/fuel 30 5 10", chat=11, user=11)
    assert all(value in second["text"] for value in ("30 km", "5.0 L", "€2.000/L"))
    await confirm(app)
    assert app.bot_data["lubelogger_client"].add_gas_record.await_args.args[1].fuel_consumed == 5


async def test_personal_confirmation_and_forced_warning(app: Application, tmp_path: Path) -> None:
    store = await settings_store(app, tmp_path)
    await store.set_active_vehicle(11, 7)
    await send(app, "/settings")
    await send(app, "menu:pref:confirm", button=True)
    await send(app, "menu:pref:warnings", button=True)
    app.bot_data["config_store"] = ConfigStore(str(tmp_path / "data.db"))
    client = app.bot_data["lubelogger_client"]
    client.odometer_record_exists.return_value = False
    client.get_latest_odometer.return_value = {"odometer": 200}
    await send(app, "/odo")
    await send(app, "456")
    assert await store.get_draft(10) is None
    client.add_odometer_record.assert_awaited_once()
    await send(app, "/odo 456", chat=11, user=11)
    assert app.user_data[11]["review"][0].vehicle == 7
    await send(app, "/odo 30")
    assert app.user_data[10]["review"][0].vehicle == 5
    client.add_odometer_record.assert_awaited_once()
    await send(app, "/cancel")
    client.odometer_record_exists.return_value = True
    await send(app, "/odo 459")
    assert "review" in app.user_data[10]
    client.add_odometer_record.assert_awaited_once()


async def test_personal_calendar_across_midnight(app: Application, tmp_path: Path) -> None:
    from datetime import date

    from bot.models.validators import personal_zone

    store = await settings_store(app, tmp_path)
    await store.set_active_vehicle(11, 7)
    await send(app, "/settings tz Pacific/Kiritimati")
    await send(app, "/settings tz Etc/GMT+12", chat=11, user=11)
    await send(app, "/settings tz Bad/Invalid")
    assert (await store.preferences(10)).timezone == "Pacific/Kiritimati"
    await send(app, "/odo 123")
    await send(app, "/service 345 Oil 22", chat=11, user=11)
    east = app.user_data[10]["review"][0].fields["date"]
    west = app.user_data[11]["review"][0].fields["date"]
    assert date.fromisoformat(east) > date.fromisoformat(west)
    await send(app, f"/fuel 45 12 23 --date {east}", chat=11, user=11)
    assert "review" not in app.user_data[11]
    assert personal_zone.get() is None


async def test_personal_shortcuts_bind_current_vehicle(app: Application, tmp_path: Path) -> None:
    store = await settings_store(app, tmp_path)
    await send(app, "/settings")
    await send(app, "menu:pref:pin_action:fuel", button=True)
    await send(app, "menu:pref:pin_action:odo", button=True)
    app.bot_data["config_store"] = ConfigStore(str(tmp_path / "data.db"))
    page = await send(app, "/start")
    assert "add:fuel:5" in str(page["reply_markup"])
    assert "add:odo:5" in str(page["reply_markup"])
    await store.set_active_vehicle(10, 9)
    await send(app, "add:fuel:5", button=True)
    assert not app.user_data[10]
    await send(app, "menu:pref:pin_action:fuel", button=True)
    page = await send(app, "/start")
    assert "add:odo:9" in str(page["reply_markup"])
    assert "add:fuel:" not in str(page["reply_markup"])
    await send(app, "add:odo:9", button=True)
    assert app.user_data[10]["odo_vehicle_override"] == 9


async def test_vehicle_permissions_every_path(app: Application, tmp_path: Path) -> None:
    from bot.models.responses import Vehicle

    store = await settings_store(app, tmp_path)
    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5, make="Private"), Vehicle(id=8, make="Shared")]
    app.bot_data["vehicle_access"] = {10: [8]}
    page = await send(app, "/vehicle")
    assert "Shared" in str(page["reply_markup"]) and "Private" not in str(page["reply_markup"])
    client.reset_mock()
    await send(app, "vehicle:5", button=True)
    await send(app, "menu:card", button=True)
    await send(app, "add:odo:5", button=True)
    await send(app, "/last fuel")
    await send(app, "/odo --vehicle 5")
    await send(app, "/service 345 Oil 21 --vehicle 5")
    await send(app, "/fuel@log_bot 345 25 32 --vehicle 5", chat=-101)
    await send(app, "/odo 456 --vehicle 8", user=11, chat=11)
    assert not client.mock_calls
    assert await store.get_draft(10) is None
    await send(app, "/odo 456 --vehicle 8")
    app.bot_data["vehicle_access"] = {10: [9]}
    client.reset_mock()
    await confirm(app)
    await send(app, "/resume")
    assert not client.mock_calls
    assert not app.user_data[10]


async def test_revoked_entries_stay_pending_without_retries(tmp_path: Path) -> None:
    from bot.services.database import init_db
    from bot.services.queue_service import QueueService

    path = str(tmp_path / "entries.db")
    await init_db(path)
    queue = QueueService(path, allowed_users=[10], vehicle_access={10: [8], 11: [9]})
    for user, vehicle in [(10, 5), (11, 9), (10, 8)]:
        await queue.enqueue(user, vehicle, "odometer", '{"date":"2025-01-01","odometer":33}')
    client = AsyncMock()
    client.odometer_record_exists.return_value = False
    result = await queue.flush(client)
    assert result.sent == 1 and result.remaining == 2
    client.odometer_record_exists.assert_awaited_once()
    client.add_odometer_record.assert_awaited_once()
    assert client.add_odometer_record.await_args.args[0] == 8
    assert all(item.retry_count == 0 for item in await queue.get_pending())


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
async def test_export_import_requires_confirmation_and_preserves_identity(
    app: Application, tmp_path: Path, lang: str
) -> None:
    from html import unescape

    store = await settings_store(app, tmp_path)
    prefs = Preferences(
        shortcuts=("fuel", "service"),
        favorite_vehicle=8,
        timezone="Europe/Riga",
        confirm=False,
        volume="imp gal",
    )
    await store.save_preferences(10, prefs, language=lang)
    page = await send(app, "menu:pref:export", button=True)
    command = unescape(page["text"].split("<code>")[1].split("</code>")[0])
    assert "user_id" not in command and "token" not in command
    await store.save_preferences(10, Preferences(), language="en" if lang != "en" else "it")
    await send(app, command)
    token, mid, _ = app.user_data[10]["restore"]
    data = "menu:pref:apply:" + token
    await send(app, data, button=True, chat=11, user=11, message_id=mid)
    assert await store.preferences(11) == Preferences()
    assert await store.preferences(10) == Preferences()
    await send(app, data, button=True, message_id=mid)
    assert await store.preferences(10) == prefs
    assert await store.get_language(10) == lang
    assert await store.get_active_vehicle(10) == 5
    await store.save_preferences(10, Preferences())
    await send(app, data, button=True, message_id=mid)
    assert await store.preferences(10) == Preferences()


@pytest.mark.parametrize(
    "data",
    [
        '{"version":2,"language":"en","preferences":{}}',
        '{"version":1,"language":"it","preferences":{"vehicle_access":{"10":[5]}}}',
        '{"version":1,"language":"it","preferences":{"favorite_vehicle":8}}',
        '{"version":1,"language":"it","preferences":{"timezone":"bad/zone"}}',
        "junk",
    ],
)
async def test_import_cannot_grant_access(app: Application, tmp_path: Path, data: str) -> None:
    store = await settings_store(app, tmp_path)
    app.bot_data["vehicle_access"] = {10: [5]}
    reply = await send(app, "/settings import " + data)
    assert "No changes" in reply["text"]
    assert "restore" not in app.user_data[10]
    assert await store.get_language(10) == "en"


async def test_restore_rechecks_access_and_cancel(app: Application, tmp_path: Path) -> None:
    from bot.models.preferences import PreferenceBackup

    store = await settings_store(app, tmp_path)
    backup = PreferenceBackup(version=1, language="it", preferences=Preferences(favorite_vehicle=9))
    command = "/settings import " + backup.model_dump_json()
    for cancel in (True, False):
        await send(app, command)
        token, mid, _ = app.user_data[10]["restore"]
        if cancel:
            await send(app, "menu:settings", button=True)
        else:
            app.bot_data["vehicle_access"] = {10: [5]}
        await send(app, "menu:pref:apply:" + token, button=True, message_id=mid)
        assert await store.preferences(10) == Preferences()
        assert await store.get_language(10) == "en"


async def test_history_private_pages(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.return_value = [
        {"date": "2026-01-01", "odometer": n, "description": f"work-{n}"} for n in range(1, 11)
    ]
    assert "work-10" in (await send(app, "/history service"))["text"]
    assert "work-1" in (await send(app, "/history service 2"))["text"]
    await send(app, "/history@log_bot service", chat=-101)
    app.bot_data["vehicle_access"] = {10: [8]}
    await send(app, "/history")
    assert client.history.await_count == 2


async def test_report_costs_are_separate(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = lambda vehicle, kind: [
        {"date": "2026-01-02", "cost": 32 if kind == "service" else 12}
    ]
    text = (await send(app, "/report"))["text"]
    assert "Maintenance · € 32.00" in text
    assert "Fuel · € 12.00" in text
    assert client.history.await_count == 2


async def test_report_periods(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.return_value = [
        {"date": "2024-12-31", "cost": 9},
        {"date": "2025-01-01", "cost": 10},
        {"date": "2025-12-31", "cost": 20},
    ]
    assert "€ 30.00" in (await send(app, "/report 2025"))["text"]
    assert "€ 20.00" in (await send(app, "/report 2025-12"))["text"]
    assert "Use /report" in (await send(app, "/report 0000"))["text"]
    assert client.history.await_count == 4


async def test_chart_zero_and_two_months(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.return_value = [
        {"date": "2024-01-03", "cost": 0},
        {"date": "2024-02-01", "cost": 42},
    ]
    text = (await send(app, "/report chart 2024"))["text"]
    assert "2024-01  ·  0.00" in text
    assert text.count("█" * 12) == 2


async def test_compare_access_before_history(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    app.bot_data["vehicle_access"] = {10: [5, 9]}
    await send(app, "/report compare 8")
    client.history.assert_not_awaited()
    client.history.side_effect = lambda vehicle, kind: [
        {"date": "2026-01-02", "cost": vehicle, "currency": "€" if vehicle == 5 else "$"}
    ]
    text = (await send(app, "/report compare 9 2026"))["text"]
    assert "#5" in text and "#9" in text and "$ 9.00" in text and "€ 5.00" in text
    assert "14.00" not in text


@pytest.mark.parametrize("fmt", ["csv", "pdf"])
async def test_private_export(app: Application, fmt: str) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.return_value = [{"date": "2026-01-03", "cost": 9}]
    doc = await send(app, f"/export {fmt} 2026")
    assert doc["protect_content"] and doc["chat_id"] == 10
    await send(app, "/export@log_bot csv", chat=-101)
    assert len(app.bot.request.sent) == 1
    app.bot_data["vehicle_access"] = {10: [6]}
    assert "text" in await send(app, "/export csv")
    assert client.history.await_count == 2


async def test_reminders_private_and_scoped(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.reminders.return_value = [
        {
            "vehicleId": "5",
            "id": "7",
            "description": "Oil",
            "userMetric": "Both",
            "dueDate": "2099-01-01",
            "dueOdometer": "123",
            "dueDistance": "-5",
        },
        {"vehicleId": 9, "description": "Other"},
    ]
    text = (await send(app, "/reminders"))["text"]
    assert "● Oil" in text and "123 km" in text and "Other" not in text
    await send(app, "/reminders@log_bot", chat=-101)
    client.reminders.assert_awaited_once_with(5)


async def test_notifications(app: Application, tmp_path: Path) -> None:
    from datetime import UTC, datetime, timedelta
    from types import SimpleNamespace

    from bot.services.notifications import Subscriptions, deliver

    await settings_store(app, tmp_path)
    path = str(tmp_path / "data.db")
    data = app.bot_data
    data.update(
        default_zone="Europe/Riga", subscriptions=Subscriptions(path), allowed_user_ids={10}
    )
    ctx = SimpleNamespace(bot_data=data, bot=AsyncMock())
    now = datetime(2026, 1, 1, 23, tzinfo=UTC)
    rows = [
        dict(id=1, metric="date", duedate="2026-01-02"),
        dict(id=2, metric="odometer", dueodometer=100, duedistance=-2),
    ]
    from bot.models.responses import Vehicle

    data["lubelogger_client"].get_vehicles.return_value = [Vehicle(id=5, licensePlate="ABC")]
    data["lubelogger_client"].reminders.return_value = rows
    assert "saved" in (await send(app, "/reminders on"))["text"]

    async def tick(at: datetime = now) -> None:
        for args in await Subscriptions(path).all():
            await deliver(ctx, *args, at)

    await tick()
    await tick()
    assert ctx.bot.send_message.await_count == 2
    rows[1]["dueodometer"] = 101
    data["vehicle_access"] = {10: [6]}
    await tick()
    assert ctx.bot.send_message.await_count == 2
    data["vehicle_access"] = {}
    await tick()
    assert ctx.bot.send_message.await_count == 3
    await data["subscriptions"].configure(10, 5, ["snooze", "2"], now)
    await tick()
    assert ctx.bot.send_message.await_count == 3
    await tick(now + timedelta(hours=2))
    assert ctx.bot.send_message.await_count == 5
    await send(app, "/reminders off")
    assert await Subscriptions(path).all() == []


async def test_quiet_monthly_outages(app: Application, tmp_path: Path) -> None:
    from datetime import UTC, datetime, timedelta
    from types import SimpleNamespace

    from bot.services.notifications import Subscriptions, deliver

    await settings_store(app, tmp_path)
    subs = Subscriptions(str(tmp_path / "data.db"))
    data = app.bot_data
    data.update(default_zone="UTC", subscriptions=subs, allowed_user_ids={10})
    ctx = SimpleNamespace(bot_data=data, bot=AsyncMock())
    now = datetime(2026, 1, 1, 23, tzinfo=UTC)
    client = data["lubelogger_client"]
    client.reminders.return_value = []
    client.history.return_value = []
    client.health_check.return_value = False
    for cmd in ("on", "quiet 22-07", "monthly on", "outages on"):
        assert "saved" in (await send(app, "/reminders " + cmd))["text"]
    assert "Use" in (await send(app, "/reminders quiet 24-07"))["text"]

    async def tick(hours: int) -> None:
        for args in await subs.all():
            await deliver(ctx, *args, now + timedelta(hours=hours))

    await tick(0)
    await tick(7)
    client.health_check.assert_not_awaited()
    await tick(8)
    await tick(9)
    assert ctx.bot.send_message.await_count == 1
    client.health_check.return_value = True
    ctx.bot.send_message.side_effect = RuntimeError()
    with pytest.raises(RuntimeError):
        await tick(10)
    ctx.bot.send_message.side_effect = None
    await tick(11)
    await tick(12)
    assert ctx.bot.send_message.await_count == 4
    assert "2025-12" in ctx.bot.send_message.await_args.kwargs["text"]
    assert client.history.await_count == 2


@pytest.mark.parametrize("kind", ["repair", "tax"])
async def test_history_extra(app: Application, kind: str) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.return_value = [
        dict(
            vehicleId="5",
            date="2026-01-02",
            description="Annual",
            cost="23.40",
            files=["private"],
            notes="private",
        ),
        dict(vehicleId="6", date="2026-01-03", description="private"),
    ]
    text = (await send(app, "/history " + kind))["text"]
    assert "Annual" in text and "23.40" in text and "private" not in text
    await send(app, "/history@log_bot " + kind, chat=-101)
    client.history.assert_awaited_once_with(5, kind)


async def test_poll_scoping(app: Application, tmp_path: Path) -> None:
    from types import SimpleNamespace

    from bot.services.notifications import Subscriptions, notify

    await settings_store(app, tmp_path)
    subs = Subscriptions(str(tmp_path / "data.db"))
    data = app.bot_data
    data.update(
        default_zone="UTC",
        subscriptions=subs,
        allowed_user_ids={10, 11, 12},
        vehicle_access={10: [5], 11: [5], 12: [6], 13: [5]},
    )
    ctx = SimpleNamespace(bot_data=data, bot=AsyncMock())
    client = data["lubelogger_client"]
    client.reminders.return_value = [dict(id=1, metric="date", duedate="2000-01-02")]
    client.health_check.return_value = True
    for user in range(10, 14):
        await subs.save(user, 5, dict(until=0, outages=True), None)
    await notify(ctx)
    client.reminders.assert_awaited_once_with(5)
    client.health_check.assert_awaited_once()
    assert [c.kwargs["chat_id"] for c in ctx.bot.send_message.await_args_list] == [10, 11]
    await notify(ctx)
    assert client.reminders.await_count == 2
    assert ctx.bot.send_message.await_count == 2


@pytest.mark.parametrize(("lang", "label"), [("en", "Source code"), ("it", "Codice sorgente")])
async def test_release_links(app: Application, lang: str, label: str) -> None:
    import tomllib

    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    tag = "v" + project["version"]
    repo = project["urls"]["Repository"]
    app.bot_data["config_store"].get_language.return_value = lang
    for cmd in ("/start", "/help"):
        text = (await send(app, cmd))["text"]
        assert "/source" in text and "/license" in text
    for cmd in ("/source", "/license"):
        text = (await send(app, cmd))["text"]
        assert label in text and project["license"] in text
        assert f"{repo}/blob/{tag}/LICENSE" in text
        assert f"{repo}/releases/download/{tag}/odobot-{tag}-source.tar.gz" in text


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
async def test_language_scope(app: Application, tmp_path: Path, lang: str) -> None:
    from bot.i18n import get_text
    from bot.services.database import init_db

    path = str(tmp_path / "users.db")
    await init_db(path)
    store = ConfigStore(path)
    app.bot_data["config_store"] = store
    other = "it" if lang == "en" else "en"
    await store.set_language(11, other)
    for chat, prefix, suffix in [(10, "", ""), (-100, "group:", "@log_bot")]:
        result = await send(app, "/lang" + suffix, chat=chat)
        data = f"{prefix}lang:{lang}"
        assert data in str(result["reply_markup"])
        changed = await send(app, data, chat=chat, button=True)
        assert changed["text"] == get_text("lang_changed", lang, language=SUPPORTED_LANGUAGES[lang])
        assert await store.get_language(10) == lang
        assert await store.get_language(11) == other


@pytest.mark.parametrize(
    ("code", "expected"),
    [("RU-ru", "ru"), ("lv_LV", "lv"), ("fr-CA", "fr"), ("xx", "en"), (None, "en")],
)
async def test_first_telegram_language(
    app: Application,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    code: str | None,
    expected: str,
) -> None:
    from bot.i18n import get_text
    from bot.services.database import init_db

    path = str(tmp_path / "language.db")
    await init_db(path)
    store = ConfigStore(path)
    app.bot_data["config_store"] = store
    monkeypatch.setitem(USER, "language_code", code)
    assert get_text("start_no_vehicle", expected) in (await send(app, "/start"))["text"]
    assert await store.get_language(10) == expected
    await send(app, "/lang")
    await send(app, "lang:pl", button=True)
    app.bot_data["config_store"] = ConfigStore(path)
    monkeypatch.setitem(USER, "language_code", "es-ES")
    await send(app, "/start")
    assert await store.get_language(10) == "pl"
    await store.save_preferences(11, Preferences())
    await send(app, "/start", user=11, chat=11)
    assert await store.get_language(11) == "en"


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
async def test_localized_validation(app: Application, lang: str) -> None:
    from bot.i18n import get_text

    app.bot_data["config_store"].get_language.return_value = lang
    await send(app, "/fuel")
    result = await send(app, "2024-02-31")
    assert get_text("invalid_date", lang) in result["text"]
    await send(app, "2024-02-29")
    result = await send(app, "-1")
    assert get_text("invalid_odometer", lang) in result["text"]
    assert app.user_data[10]["fuel_date"] == "2024-02-29"
    app.bot_data["lubelogger_client"].add_gas_record.assert_not_awaited()


async def test_vehicle_costs(app: Application) -> None:
    from bot.models.responses import Vehicle

    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [
        Vehicle(id=8, purchasePrice=999),
        Vehicle(id=5, purchasePrice="100,50"),
    ]
    client.history.side_effect = lambda vehicle, kind: [
        {"date": "2026-03-01", "cost": "2.50"},
        {"vehicleId": 8, "date": "2026-03-01", "cost": 999},
    ]
    text = (await send(app, "/report costs"))["text"]
    for category in (
        "Fuel",
        "Maintenance",
        "Repairs",
        "Upgrades",
        "Supplies",
        "Taxes",
        "Inspections",
    ):
        assert f"{category} · € 2.50" in text
    assert "Recorded expenses · € 17.50" in text
    assert "Purchase price · € 100.50" in text
    assert "With purchase · € 118.00" in text
    assert "999" not in text
    assert "No records" in (await send(app, "/report costs 2025"))["text"]
    assert client.get_vehicles.await_count == 2


async def test_partial_costs(app: Application) -> None:
    from bot.exceptions import LubeLoggerApiError

    client = app.bot_data["lubelogger_client"]

    def records(vehicle: int, kind: str) -> list[dict[str, object]]:
        if kind == "inspection":
            raise LubeLoggerApiError(404, "private")
        return [
            {"date": "2026-01-01", "cost": value, "currency": currency}
            for value, currency in [(1, "USD"), (2, "€"), (None, "€")]
        ]

    client.history.side_effect = records
    client.get_vehicles.return_value = []
    text = (await send(app, "/report costs"))["text"]
    assert "Inspections · Unavailable" in text and "private" not in text
    assert "Recorded expenses · USD 6.00" in text and "Recorded expenses · € 12.00" in text
    assert "Excluded missing or invalid costs · 6" in text
    assert "Purchase price · Unavailable" in text
    client.get_vehicles.side_effect = LubeLoggerApiError(403, "private")
    assert "Purchase price · Unavailable" in (await send(app, "/report costs"))["text"]
    text = (await send(app, "/report costs 2026-01"))["text"]
    assert "Purchase price" not in text and "USD 6.00" in text


async def test_costs_skip_bad_row(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = lambda vehicle, kind: (
        [{"date": "bad", "cost": 100}, {"date": "2026-01-03", "cost": 10}]
        if kind == "service"
        else []
    )
    text = (await send(app, "/report costs 2026"))["text"]
    assert "Recorded expenses · € 10.00" in text
    assert "Excluded missing or invalid costs · 1" in text


async def test_cost_metrics_and_pdf(app: Application, monkeypatch: pytest.MonkeyPatch) -> None:
    from datetime import date

    from bot.exceptions import LubeLoggerApiError
    from bot.i18n import get_text
    from bot.models.responses import Vehicle

    monkeypatch.setattr("bot.handlers.report.record_today", lambda: date(2026, 3, 10))
    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5, purchasePrice=900, purchaseDate="2026-01-21")]
    items = {
        "odo": [{"date": "2026-02-01", "odometer": 200}, {"date": "2026-02-25", "odometer": 800}],
        "service": [{"date": "2026-02-21", "cost": 120}],
    }

    def records(vehicle: int, kind: str) -> list[dict[str, object]]:
        if kind == "odo" and kind not in items:
            raise LubeLoggerApiError(404, "missing")
        return items.get(kind, [])

    client.history.side_effect = records
    text = (await send(app, "/report costs"))["text"]
    assert "Monthly incl. purchase (3) · € 340.00" in text
    assert "Running costs per month (3) · € 40.00" in text
    assert "Running costs per km (600.0 km) · € 0.200" in text
    assert (await send(app, "/report costs pdf 2026-02"))["protect_content"]
    del items["odo"]
    assert "per km · Unavailable" in (await send(app, "/report costs 2026"))["text"]
    monkeypatch.setattr("bot.handlers.report.pdf_report", too_big_pdf)
    assert (await send(app, "/report costs pdf"))["text"] == get_text("export_limit", "en")


def too_big_pdf(*args: object) -> None:
    raise OverflowError


async def test_ownership_distance(app: Application) -> None:
    from bot.models.responses import Vehicle

    client = app.bot_data["lubelogger_client"]
    client.get_vehicles.return_value = [Vehicle(id=5, purchasePrice=500, purchaseDate="2026-02-01")]
    readings = [
        {"date": "2026-01-01", "odometer": 100},
        {"vehicleId": 8, "date": "2026-02-01", "odometer": 500},
        {"date": "bad", "odometer": 700},
        {"date": "2026-02-01", "odometer": 1000},
        {"date": "2026-02-11", "odometer": 1100},
    ]
    client.history.side_effect = lambda v, k: {
        "odo": readings,
        "fuel": [{"date": "2026-02-03", "cost": 20, "odometer": 0}],
    }.get(k, [])
    text = (await send(app, "/report costs"))["text"]
    assert "Fuel / km · € 0.200" in text and "With purchase / km · € 5.200" in text
    assert "Estimated" not in text and "supplies" not in text.lower()
    readings.append({"date": "2026-02-12", "odometer": 1})
    assert "meter reset" in (await send(app, "/report costs"))["text"]


async def test_private_identity(app: Application) -> None:
    from bot.models.responses import Vehicle

    client = app.bot_data["lubelogger_client"]
    profile = Vehicle(id=5, make="Volvo", model="V70", licensePlate="AB-1234")
    client.get_vehicles.return_value = [profile]
    client.history.return_value = []
    assert profile.label(False) == "Volvo V70"
    assert profile.label() in (await send(app, "/history"))["text"]
    assert profile.label() in (await send(app, "/report costs"))["text"]
    assert "AB-1234" not in str(await send(app, "/vehicle@log_bot", chat=-101))


async def test_cost_shares_per_currency(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = lambda v, k: [
        {"date": "2026-03-01", "cost": value, "currency": unit}
        for unit, value in {"fuel": [("€", 30), ("USD", 5)], "repair": [("€", 70), ("GBP", 0)]}.get(
            k, []
        )
    ]
    text = (await send(app, "/report costs 2026"))["text"]
    assert "Fuel · € 30.00 · 30.0%" in text
    assert "Fuel · USD 5.00 · 100.0%" in text
    assert "Repairs · GBP 0.00 ·" not in text


async def test_cost_chart(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = lambda v, k: (
        [{"date": "2026-03-01", "cost": 10}] if k in ("fuel", "repair") else []
    )
    text = (await send(app, "/report costs chart 2026"))["text"]
    assert "2026-03  " + "█" * 12 + "  20.00" in text


async def test_compare_expense_periods(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    for args in ("", "2026", "2025 2026-03", "2026-10 2026-13"):
        assert "Use /report" in (await send(app, "/report costs compare " + args))["text"]
    client.history.side_effect = lambda v, k: (
        [
            {"date": "2025-01-03", "cost": 20},
            {"date": "2026-02-01", "cost": 30},
            {"date": "2026-02-02", "cost": None},
        ]
        if k == "supply"
        else []
    )
    for args in ("2025 2026", "2025-01 2026-02"):
        text = (await send(app, "/report costs compare " + args))["text"]
        assert "Recorded expenses · € 20.00 → € 30.00 (+10.00)" in text
        assert "Excluded" in text
    assert "No records" in (await send(app, "/report costs compare 2020 2021"))["text"]


async def test_nonfuel_costs(app: Application) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = lambda v, k: {
        "odo": [{"date": "2026-03-01", "odometer": 100}, {"date": "2026-03-28", "odometer": 300}],
        "fuel": [{"date": "2026-03-02", "cost": 40}],
        "tax": [{"date": "2026-03-02", "cost": 60}],
    }.get(k, [])
    text = (await send(app, "/report costs 2026-03"))["text"]
    assert "Excluding fuel · € 60.00" in text
    assert "Monthly excluding fuel · € 60.00" in text
    assert "Excluding fuel / km · € 0.300" in text
    assert "Running costs per km (200.0 km) · € 0.500" in text


async def test_home_displays_installed_release(app: Application) -> None:
    import tomllib

    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    expected = f"OdoBot v{version}"
    for vehicle in (None, 5):
        app.bot_data["config_store"].get_active_vehicle.return_value = vehicle
        for cmd in ("/start", "menu:home"):
            text = (await send(app, cmd, button=cmd == "menu:home"))["text"]
            assert text.endswith(expected) and text.count(expected) == 1
    assert expected not in (await send(app, "/start@log_bot", chat=-101))["text"]
