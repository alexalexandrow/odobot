"""Help command handler."""

from __future__ import annotations

from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from bot.command_catalog import COMMAND_CATALOG
from bot.handlers.screens import show
from bot.i18n import get_text
from bot.release import installed_tag, project_metadata
from bot.services.config_store import ConfigStore


def build_help_message(lang: str) -> str:
    """Build localized, HTML-formatted help text from the command catalog."""
    title = escape(get_text("help_title", lang), quote=False)
    lines = [f"<b>{title}</b>", ""]
    current_section: str | None = None

    for command in COMMAND_CATALOG:
        if not command.show_in_help:
            continue

        if command.section_key != current_section:
            if current_section is not None:
                lines.append("")
            section = escape(get_text(command.section_key, lang), quote=False)
            lines.append(f"<b>{section}</b>")
            lines.append("")
            current_section = command.section_key

        description = escape(get_text(command.description_key, lang), quote=False)
        command_text = f"/{command.name}"
        if command.usage_key is not None:
            usage = get_text(command.usage_key, lang)
            if usage.startswith(command_text):
                arguments = usage[len(command_text) :].strip()
                usage_html = escape(arguments, quote=False)
                command_text = f"{command_text} <code>{usage_html}</code>"
            else:
                usage_html = escape(usage, quote=False)
                command_text = f"{command_text} <code>{usage_html}</code>"

        lines.append(f"{command_text} — {description}")

    return "\n".join(lines)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the localized list of available bot commands."""
    config_store: ConfigStore = context.bot_data["config_store"]
    user_id = update.effective_user.id
    lang = await config_store.get_language(user_id)
    text = build_help_message(lang)
    keyboard = None
    if update.effective_chat.type == ChatType.PRIVATE:
        text += "\n\n" + escape(get_text("help_examples", lang))
        buttons = [
            InlineKeyboardButton("/" + c.name, callback_data="menu:example:" + c.name)
            for c in COMMAND_CATALOG
            if c.show_in_help
        ]
        keyboard = InlineKeyboardMarkup([buttons[i : i + 3] for i in range(0, len(buttons), 3)])
    await show(update, text, lang, keyboard, html=True)


async def help_example(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str) -> None:
    command = next((c for c in COMMAND_CATALOG if c.name == name and c.show_in_help), None)
    if command is None:
        return
    lang = await context.bot_data["config_store"].get_language(update.effective_user.id)
    examples = {
        "fuel": ["/fuel 45000 42.5 78.90"],
        "service": [get_text("example_service", lang)],
        "odo": ["/odo 45200"],
        "last": ["/last fuel", "/last odo"],
    }.get(name, ["/" + name])
    lines = [
        f"<b>{escape(get_text(command.description_key, lang))}</b>",
        escape(get_text("help_hint_" + name, lang)),
    ]
    lines.extend(f"<code>{escape(example, quote=False)}</code>" for example in examples)
    await show(update, "\n\n".join(lines), lang, html=True, back="help")


async def distribution_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Offer the exact release sources and terms without contacting LubeLogger."""
    lang = await context.bot_data["config_store"].get_language(update.effective_user.id)
    project = project_metadata()
    tag = installed_tag()
    repo = project["urls"]["Repository"].rstrip("/")
    text = get_text(
        "distribution",
        lang,
        tag=tag,
        license=project["license"],
        terms=f"{repo}/blob/{tag}/LICENSE",
        source=f"{repo}/releases/download/{tag}/odobot-{tag}-source.tar.gz",
    )
    await show(update, text, lang)
