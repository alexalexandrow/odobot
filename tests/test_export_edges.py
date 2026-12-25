"""Private export boundaries and resource limits."""

from unittest.mock import patch

import pytest
from telegram.ext import Application

from bot.handlers import export
from bot.i18n import get_text
from bot.services.pdf import pdf_report
from tests.test_analytics import entry
from tests.test_dispatch import app, send
from tests.test_record_edges import dialog

__all__ = ["app"]


@pytest.mark.parametrize(
    ("cmd", "key"),
    [
        ("/export bad", "export_use"),
        ("/export pdf 0000", "export_use"),
        ("/export csv", "report_empty"),
        ("/history unknown", "hist_use"),
    ],
)
async def test_bad_arguments_or_empty_history(app: Application, cmd: str, key: str) -> None:
    app.bot_data["lubelogger_client"].history.return_value = []
    assert get_text(key, "en") in (await send(app, cmd))["text"]


@pytest.mark.parametrize("cmd", ["/history fuel", "/report", "/export pdf", "/reminders"])
async def test_unreadable_history(app: Application, cmd: str) -> None:
    client = app.bot_data["lubelogger_client"]
    client.history.side_effect = ValueError("private")
    client.reminders.side_effect = ValueError("private")
    assert get_text("lubelogger_error", "en") in (await send(app, cmd))["text"]


async def test_private_export_limits(app: Application) -> None:
    update, ctx = dialog(app)
    update.effective_chat = type("Group", (), {"type": "supergroup"})
    await export.export_command(update, ctx)
    update.message.reply_document.assert_not_awaited()
    app.bot_data["config_store"].get_language.assert_not_awaited()
    with patch.object(export, "load_rows", return_value=[entry(10)]):
        for kind, name in [("csv", "csv_file"), ("pdf", "pdf_report")]:
            with patch.object(export, name, side_effect=OverflowError):
                assert (await send(app, "/export " + kind))["text"] == get_text(
                    "export_limit", "en"
                )


def test_csv_size_check() -> None:
    from io import StringIO

    class FullBuffer(StringIO):
        def tell(self) -> int:
            return 8_000_001

    with patch.object(export, "StringIO", FullBuffer), pytest.raises(OverflowError):
        export.csv_file([entry(10)])


def test_pdf_page_limits() -> None:
    import re

    data = pdf_report([entry(10, 0)], 5, "", "en", ["line"] * 26)
    assert len(re.findall(rb"/Type\s*/Page\b", data)) == 2
    with pytest.raises(OverflowError):
        pdf_report([], 5, "", "en", ["line"] * 2501)


def test_pdf_category_pagination() -> None:
    import re

    rows = [entry(i, date=f"{2020 + i // 12}-{1 + i % 12:02d}-01") for i in range(60)]
    for subset, pages in [(rows[:6], 2), (rows, 3)]:
        data = pdf_report(subset, 5, "", "en", ["Recorded expenses · € 5"] * 21)
        assert len(re.findall(rb"/Type\s*/Page\b", data)) == pages


def test_pdf_currency_charts_paginate() -> None:
    import re

    rows = [entry(i, i, currency=str(i)) for i in range(7)]
    data = pdf_report(rows, 5, "", "en", [], financial=True)
    assert len(re.findall(rb"/Type\s*/Page\b", data)) >= 3
