from decimal import Decimal

import pytest

from bot.languages import SUPPORTED_LANGUAGES
from bot.services.analytics import Entry, parse_entry, totals
from bot.units import DisplayUnits


def entry(odo: int, cost: object = 5, **kwargs: object) -> Entry:
    return parse_entry(
        {
            "date": "2026-01-02",
            "odometer": odo,
            "cost": cost,
            "fuelConsumed": 10,
            "isFillToFull": True,
            **kwargs,
        },
        "fuel",
        DisplayUnits(),
    )


def test_currency_and_missing_cost() -> None:
    rows = [entry(10, "1,1"), entry(20, "0.20"), entry(30, 4, currency="$"), entry(40, "NaN")]
    assert totals(rows) == {("fuel", "€"): Decimal("1.30"), ("fuel", "$"): Decimal(4)}


def test_full_intervals_and_gaps() -> None:
    from bot.services.analytics import consumption

    assert consumption([entry(100), entry(200, isFillToFull=False), entry(500)]) == {
        DisplayUnits(): 5
    }
    assert consumption([entry(100), entry(300, missedFuelUp=True)]) == {}
    assert consumption([entry(100), entry(300, missedFuelUp=True), entry(400)]) == {
        DisplayUnits(): 10
    }
    assert consumption([entry(100), entry(100)]) == {}
    assert consumption([entry(100), entry(15)]) == {}
    assert consumption([entry(100), entry(200, volumeUnit="gal")]) == {}
    assert (
        consumption([entry(100), entry(150, fuelConsumed=None, isFillToFull=False), entry(400)])
        == {}
    )


def test_cost_per_distance() -> None:
    from bot.services.analytics import fuel_per_distance

    assert fuel_per_distance([entry(1, 99), entry(51, 5, isFillToFull=False), entry(101, 10)]) == {
        DisplayUnits(): Decimal("0.15")
    }
    assert not fuel_per_distance([entry(1), entry(11, None)])
    assert not fuel_per_distance([entry(1), entry(11, currency="USD")])


def test_month_boundaries() -> None:
    from bot.services.analytics import period_key, select_period

    assert period_key(["2024-02"]) == "2024-02"
    assert period_key(["2024-13"]) is None
    leap = entry(1, date="2024-02-29")
    assert select_period([leap, entry(2, date="2024-03-01")], "2024-02") == [leap]


def test_csv_escaping() -> None:
    import csv
    from io import StringIO

    from bot.handlers.export import csv_file

    data = csv_file([entry(20, description=' =HYPERLINK("bad")\n,è', currency="@x")])
    header, row = csv.reader(StringIO(data.decode("utf-8-sig")))
    assert len(header) == len(row)
    assert row[8].startswith("' =") and row[7] == "'@x"
    assert row[2] == "20"


@pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
def test_pdf_export(lang: str) -> None:
    from bot.handlers.report import summary
    from bot.services.pdf import pdf_report

    rows = [entry(i, date=f"202{year}-{i:02d}-01") for year in range(5) for i in range(1, 13)]
    data = pdf_report(rows, 8, "", lang, summary(rows, lang))
    assert data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF")
    assert data.count(b"/Type /Page\n") >= 2


def test_energy_isolation() -> None:
    from bot.services.analytics import consumption

    start = entry(0, volumeUnit="kWh")
    end = entry(50, volumeUnit="kWh")
    assert consumption([start, end]) == {DisplayUnits(volume="kWh"): 20}
    assert consumption([start, entry(25), end]) == {}


def test_numeric_boundaries() -> None:
    from bot.handlers.report import summary
    from bot.i18n import get_text
    from bot.services.analytics import monthly, number

    assert number("9999999999999999.99") == Decimal("9999999999999999.99")
    assert number("1e-12") == Decimal("0.000000000001")
    for value in ("1e-13", "1e16", "NaN", "-0.01", "Infinity", False):
        assert number(value) is None
    rows = [entry(10, None), entry(20, 0)]
    assert monthly(rows) == {("fuel", "€"): {"2026-01": 0}}
    assert get_text("report_incomplete", "en") + " · 1" in summary(rows, "en")


def test_metadata_boundaries() -> None:
    import pytest

    from bot.handlers.history import line
    from bot.services.analytics import period_key

    assert period_key(["2024", "02"]) is None
    assert line(entry(5, volumeUnit="kWh")) == "2026-01-02 · 5 km · 10 kWh · €5"
    assert "kWh" not in line(entry(5, volumeUnit="kWh", fuelConsumed=None))
    for label in (" ", "abc\ndef", "x" * 17):
        with pytest.raises(ValueError, match="Invalid unit"):
            entry(10, distanceUnit=label)


def test_cost_denominators() -> None:
    from datetime import date

    from bot.services.analytics import expense_months, travelled_km

    today = date(2026, 3, 10)
    assert expense_months("", "2025-12-01", today, today) == 4
    assert expense_months("", "", today, today) == 1
    assert expense_months("2026", "", today, today) == 3
    assert expense_months("2025", "", today, today) == 12
    assert expense_months("2026-03", "", today, today) == 1
    assert travelled_km([entry(120), entry(100)]) == 20
    assert travelled_km([entry(100), entry(100)]) is None
    assert travelled_km([entry(110), entry(10, date="2026-02-01")]) is None
    assert travelled_km([entry(100), entry(120, distanceUnit="mi")]) is None
    assert travelled_km([entry(0, distanceUnit="mi"), entry(1, distanceUnit="mi")]) == Decimal(
        "1.609344"
    )
