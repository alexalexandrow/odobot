# OdoBot languages

For a new profile, OdoBot uses the primary language of the first authorized
Telegram update. For example, `fr-CA` selects French. Missing and unsupported
codes select English. The stored choice survives restarts and client language
changes. Use `/lang` to change it. Restoring a settings backup can also change
the language. Telegram's slash-command list follows the client language.

![The OdoBot language picker with all eight supported languages](../catalog/media/languages.png)

## Language matrix

These examples show the same date and amount. Each language uses one
display convention across regions. The currency comes from the record or
your settings. OdoBot does not convert values or change the configured units.

| Language | Code | Fuel answers | Date | Amount |
| --- | --- | --- | --- | --- |
| English | en | yes / no | 2026-03-14 | €12345.60 |
| Italiano | it | sì / no | 14/03/2026 | 12.345,60 € |
| Русский | ru | да / нет | 14.03.2026 | 12 345,60 € |
| Latviešu | lv | jā / nē | 14.03.2026 | 12 345,60 € |
| Deutsch | de | ja / nein | 14.03.2026 | 12.345,60 € |
| Polski | pl | tak / nie | 14.03.2026 | 12 345,60 € |
| Español | es | sí / no | 14/03/2026 | 12.345,60 € |
| Français | fr | oui / non | 14/03/2026 | 12 345,60 € |

Enter dates as `YYYY-MM-DD` and report periods as `YYYY-MM` or `YYYY`.
Enter amounts without thousands separators. Command names, flags and
selectors such as `/last fuel` stay the same. CSV exports, stored payloads
and API requests retain machine-readable values. Ambiguous dates received
from the server are displayed unchanged.

## Contributing translations

1. Register the base code and native name in [languages.py](../bot/languages.py).
   Copy [en.json](../bot/locales/en.json) to a JSON file named after the code.
2. Keep all keys, placeholders and command syntax. Translate the yes and no
   button words after the emoji. These words also drive typed answers.
3. Choose date, grouping and currency conventions in [regional.py](../bot/regional.py).
   Extend the example matrix and [format tests](../tests/test_regional.py).
4. Run the tests below. Check the rendered PDF, long buttons and natural
   wording with a speaker of the language before recommending a translation.

```bash
uv run --locked pytest tests/test_locales.py tests/test_regional.py tests/test_dispatch.py tests/test_analytics.py
```

The tests cover raw JSON before fallback, format fields, command descriptions,
font coverage, language isolation, guided entry, validation, confirmation,
offline queue delivery, reports and settings restores. They use local Telegram
and LubeLogger substitutes. See the [contribution guide](../CONTRIBUTING.md)
for full release checks.
