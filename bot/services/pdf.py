"""Paginated private PDF report, generated entirely in memory."""

from io import BytesIO
from pathlib import Path
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from bot.i18n import get_text
from bot.models.responses import Vehicle
from bot.regional import display_date, number
from bot.services.analytics import Entry, monthly, monthly_expenses, totals


def pdf_report(
    rows: list[Entry],
    vehicle: int,
    period: str,
    lang: str,
    summary: list[str],
    profile: Vehicle | None = None,
    financial: bool = False,
) -> bytes:
    buffer = BytesIO()
    fonts = Path(__file__).resolve().parents[1] / "fonts"
    for font in ("DejaVuSans", "DejaVuSans-Bold"):
        pdfmetrics.registerFont(TTFont(font, str(fonts / (font + ".ttf"))))
    page = Canvas(buffer, pagesize=A4)
    page.setTitle(f"OdoBot · #{vehicle}")
    navy = "#132E48"
    teal = "#007D75"
    muted = "#506779"

    def label(
        x: int,
        y: int,
        text: str,
        size: int = 10,
        color: str = navy,
        bold: bool = False,
        right: bool = False,
    ) -> None:
        face = "DejaVuSans-Bold" if bold else "DejaVuSans"
        text = text.replace("₽", "RUB")
        page.setFont(face, size)
        page.setFillColor(color)
        if right:
            page.drawRightString(x, y, text)
        else:
            page.drawString(x, y, text)

    def header() -> int:
        if page.getPageNumber() > 100:
            raise OverflowError
        page.setFillColor(navy)
        page.rect(0, 727, 596, 116, stroke=0, fill=1)
        label(40, 800, "ODOBOT   /   LUBELOGGER", 10, "#77EAD5", True)
        title = get_text(
            "report_title", lang, vehicle=vehicle, period=period or get_text("report_all", lang)
        )
        if profile:
            title = profile.label() + " · " + title.partition(" · ")[2]
        label(
            40,
            754,
            title,
            min(21, 515 * 21 / pdfmetrics.stringWidth(title, "DejaVuSans-Bold", 21)),
            "#ffffff",
            True,
        )
        page.setStrokeColor("#D7E4ED")
        page.line(40, 53, 555, 53)
        label(40, 33, "OdoBot", 9, muted)
        label(555, 33, str(page.getPageNumber()), 9, muted, right=True)
        return 692

    y = header()
    for line in (part for item in summary for part in wrap(item, 76, break_long_words=False)):
        if y < 90:
            page.showPage()
            y = header()
        key, separator, value = line.partition(" · ")
        strong = key in {get_text("cost_total", lang), get_text("cost_combined", lang)}
        if separator:
            page.setFillColor("#CEF4EB" if strong else "#F1F6FA")
            page.roundRect(40, y - 6, 515, 18 if financial else 23, 3, stroke=0, fill=1)
            for x, text, width, right in ((49, key, 275, False), (546, value, 212, True)):
                size = min(11, width / max(1, pdfmetrics.stringWidth(text, "DejaVuSans-Bold", 1)))
                label(x, y, text, size, teal if strong else navy, strong or right, right)
        else:
            label(
                41,
                y,
                line,
                min(10, 510 / max(1, pdfmetrics.stringWidth(line, "DejaVuSans", 1))),
                muted,
            )
        y -= 20 if financial else 25
    series = monthly_expenses(rows) if financial else {}
    palette = ("#007D75", "#367AC1", "#D77A25", "#7755A9", "#B84465", "#508A34", "#44717D")
    grouped = totals(rows)
    for _, currency in series:
        values = sorted(
            (
                (value, kind)
                for (kind, unit), value in grouped.items()
                if unit == currency and value
            ),
            reverse=True,
        )
        if not values:
            continue
        if y < 246:
            page.showPage()
            y = header()
        total = sum(v for v, _ in values)
        angle = 90.0
        for i, (value, kind) in enumerate(values):
            color = palette[i % len(palette)]
            extent = float(value / total * 360)
            page.setFillColor(color)
            page.wedge(47, y - 145, 187, y - 5, angle, -extent, fill=1, stroke=0)
            angle -= extent
            baseline = y - 20 - i * 19
            page.rect(214, baseline, 9, 9, fill=1, stroke=0)
            label(232, baseline, get_text("hist_" + kind, lang), 10)
            label(
                550,
                baseline,
                number(f"{100 * value / total:.1f}", lang) + "%",
                10,
                navy,
                True,
                True,
            )
        page.setFillColor("#ffffff")
        page.circle(117, y - 75, 44, fill=1, stroke=0)
        label(
            117 - int(pdfmetrics.stringWidth(currency, "DejaVuSans-Bold", 9) / 2),
            y - 78,
            currency,
            9,
            navy,
            True,
        )
        y -= 166
    series.update(sorted(monthly(rows).items()))
    for (kind, currency), values in series.items():
        # Keep a category on one page whenever it fits on a fresh page.
        if y < 130 + 17 * min(len(values) - 1, 33):
            page.showPage()
            y = header()
        peak = max(values.values())
        for i, (month, value) in enumerate(sorted(values.items())):
            if y < (130 if i == 0 else 76):
                page.showPage()
                y = header()
                i = 0
            if i == 0:
                y -= 14
                label(
                    40,
                    y,
                    get_text("cost_total" if kind == "total" else "hist_" + kind, lang)
                    + "  /  "
                    + currency,
                    12,
                    teal,
                    True,
                )
                y -= 28
            label(40, y, display_date(month, lang), 10, muted)
            page.setFillColor("#E8F0F6")
            page.rect(116, y - 1, 276, 10, fill=1, stroke=0)
            if peak:
                page.setFillColor(teal if kind == "fuel" else "#367AC1")
                page.rect(116, y - 1, float(value / peak) * 276, 10, fill=1, stroke=0)
            label(555, y, number(f"{value:.2f}", lang), 10, navy, right=True)
            y -= 17
    page.save()
    return buffer.getvalue()
