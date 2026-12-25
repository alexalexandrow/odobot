"""Private Telegram screens shared by commands and inline buttons."""

import json

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType, ParseMode
from telegram.ext import ContextTypes

from bot.handlers.personal import labels, personal
from bot.i18n import get_text, get_text_with_units
from bot.middleware.group_guard import group_choice
from bot.release import installed_tag
from bot.services.assistance import last_mileage


def menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(get_text("menu_" + item, lang), callback_data="menu:" + item)
                for item in row
            ]
            for row in (
                ("vehicle", "card"),
                ("fuel", "odo"),
                ("status", "queue"),
                ("lang", "help"),
                ("settings",),
            )
        ]
    )


async def show(
    update: Update,
    text: str,
    lang: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    *,
    html: bool = False,
    home: bool = False,
    back: str | None = None,
    edit: bool = False,
) -> None:
    """Edit a button screen in place or send a response to a slash command."""
    options = {}
    if html:
        options["parse_mode"] = ParseMode.HTML
    if update.effective_chat.type == ChatType.PRIVATE:
        if home:
            text += f"\n\nOdoBot {installed_tag()}"
            reply_markup = reply_markup or menu_keyboard(lang)
        else:
            rows = list(reply_markup.inline_keyboard) if reply_markup else []
            reply_markup = InlineKeyboardMarkup(
                [
                    *rows,
                    navigation(lang, back=back),
                ]
            )
    if reply_markup:
        options["reply_markup"] = reply_markup
    if edit or update.message is None:
        await update.callback_query.edit_message_text(text, **options)
    else:
        await update.message.reply_text(text, **options)


def navigation(
    lang: str, *, back: str | None = None, draft: bool = False
) -> list[InlineKeyboardButton]:
    buttons = []
    if back:
        buttons.append(
            InlineKeyboardButton(get_text("menu_back", lang), callback_data="menu:" + back)
        )
    if draft:
        buttons.append(
            InlineKeyboardButton(get_text("menu_cancel", lang), callback_data="menu:cancel")
        )
    buttons.append(InlineKeyboardButton(get_text("menu_home", lang), callback_data="menu:home"))
    return buttons


async def prompt(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    lang: str,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    *,
    edit: bool = False,
) -> None:
    """Remember the latest prompt so earlier keyboards cannot answer a new draft."""
    kwargs = {}
    private = update.effective_chat.type == ChatType.PRIVATE
    if private:
        rows = list(reply_markup.inline_keyboard) if reply_markup else []
        reply_markup = InlineKeyboardMarkup(
            [*rows, navigation(lang, draft=True, back=context.user_data.get("draft_back"))]
        )
    if reply_markup:
        kwargs["reply_markup"] = reply_markup
    if edit or update.message is None:
        await update.callback_query.edit_message_text(text, **kwargs)
        message = update.callback_query.message
    else:
        message = await update.message.reply_text(text, **kwargs)
    if private:
        context.user_data["draft_prompt"] = message.message_id
        fields = {
            k: v
            for k, v in context.user_data.items()
            if k.startswith(("fuel_", "service_", "odo_"))
        }
        await context.bot_data["config_store"].put_draft(
            update.effective_user.id, "guided", json.dumps({"guided": fields})
        )


def clear_prompt(context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("draft_mileage", None)
    context.user_data.pop("draft_prompt", None)
    context.user_data.pop("draft_back", None)


async def selector(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    lang: str,
    keyboard: InlineKeyboardMarkup,
) -> None:
    if update.effective_chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        await group_choice(update, context, text, keyboard)
    else:
        await show(update, text, lang, keyboard)


async def mileage_prompt(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str, text: str, *, edit: bool = False
) -> None:
    if update.effective_chat.type == ChatType.PRIVATE:
        vehicle = next(
            context.user_data[k]
            for k in ("fuel_vehicle_id", "service_vehicle_id", "odo_vehicle_override")
            if k in context.user_data
        )
        latest = await last_mileage(context.bot_data["lubelogger_client"], vehicle)
        if latest:
            context.user_data["draft_mileage"] = latest
            text += "\n" + get_text_with_units(
                labels(context), "reuse_mileage", lang, reading=latest
            )
    await prompt(update, context, lang, text, edit=edit)


def mileage_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    text = update.message.text.strip()
    if text == "=":
        return str(context.user_data.get("draft_mileage", ""))
    return text


async def home_screen(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str, text: str, vehicle: int | None
) -> None:
    shortcuts = personal(context).shortcuts
    keyboard = None
    if shortcuts and vehicle and update.effective_chat.type == ChatType.PRIVATE:
        pinned = [
            [
                InlineKeyboardButton(
                    f"{get_text('add_' + action, lang)} · #{vehicle}",
                    callback_data=f"add:{action}:{vehicle}",
                )
            ]
            for action in shortcuts
        ]
        keyboard = InlineKeyboardMarkup([*pinned, *menu_keyboard(lang).inline_keyboard])
    await show(update, text, lang, keyboard, home=True)
