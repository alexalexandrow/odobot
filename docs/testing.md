# Testing and coverage

Run from the repository root with synthetic configuration and disposable
storage. CI tests Python 3.11 and 3.15. Download the corresponding coverage
artifact within 14 days and open index.html locally.

```bash
uv run --locked pytest --cov=bot --cov-branch --cov-fail-under=100 --cov-report=term-missing \
  --cov-report=html:htmlcov --cov-report=json:htmlcov/coverage.json
```

The combined rate counts executed statements and taken branch outcomes
together. A high score alone cannot establish that assertions are correct.
Baseline v1.9.2 had 503 passing tests, 89.68% line coverage and 82.69%
branch coverage. Live Telegram and NAS checks remain separate.

## Release evidence

| Version | Local tests | Statement coverage | Branch coverage |
| --- | ---: | ---: | ---: |
| 1.15.11 | 848 | 3,583 / 3,583 | 976 / 976 |
| 1.15.10 | 847 | 3,583 / 3,583 | 976 / 976 |
| 1.15.9 | 847 | 3,583 / 3,583 | 976 / 976 |
| 1.15.0 | 838 | 3,420 / 3,420 | 896 / 896 |
| 1.14.4 | 830 | 3,306 / 3,306 | 854 / 854 |
| 1.14.3 | 830 | 3,306 / 3,306 | 854 / 854 |
| 1.13.14 | 828 | 3,306 / 3,306 | 854 / 854 |
| 1.13.11 | 828 | 3,306 / 3,306 | 854 / 854 |
| 1.13.0 | 823 | 3,306 / 3,306 | 854 / 854 |
| 1.11.8 | 602 | 3,236 / 3,236 | 830 / 830 |

On 2026-12-21 the ARM64 upgrade probe used the published v1.14.3 image
and a local v1.14.4 build under QEMU. The synthetic SQLite profile passed
upgrade, rollback and restore with schema revision 1.

The 1.13.0 run on 2026-12-16 measured the `bot/` package with four
excluded lines. Test counts include parametrized cases. Report a fresh
measurement with its tag whenever the suite changes. See the
[release checklist](release-readiness.md) for scans and deployment tests.

## Historical coverage work

### Block A · v1.10.3

Startup, shutdown, scheduled cleanup and the diagnostic loop run with
local SQLite, simulated signals and no external polling.

Local Python 3.15 results with 513 passing tests covered 91.82% of lines, 84.99% of branches and 90.43% combined.

### Block B · v1.10.8

Conversation tests send real Telegram update objects through a local transport.
They exercise retries, invalid drafts, cancellations, unavailable vehicles,
time zone selection and removal of inaccessible favorites from backups.

Local Python 3.15 results with 530 passing tests covered 95.90% of lines, 89.35% of branches and 94.56% combined.

### Block C · v1.10.13

Failure tests cover malformed API data, retries after uncertain writes,
revoked access, delivery conflicts and damaged SQLite state. Run
`bash .github/scripts/check-legacy.sh` to repeat both legacy round trips.

Local Python 3.15 results with 559 passing tests covered 97.86% of lines, 93.98% of branches and 97.07% combined.

### Block D · v1.10.18

Generated examples check exact costs by currency, charge intervals and CSV
escaping. Boundary tests exercise leap dates, DST, document limits, long
messages, restart prompts and command-line exits. Both downloaded reports
from [CI](https://github.com/alexalexandrow/odobot/actions/runs/49129916833)
show zero missed statements and branches. The four baseline exclusions are
unchanged. Python 3.11 counts 3,250 statements and 3.15 counts 3,226.

Local Python 3.15 results with 595 passing tests covered 100.00% of lines, 100.00% of branches and 100.00% combined.

### Block E · v1.10.22

The [final CI run](https://github.com/alexalexandrow/odobot/actions/runs/49132844341)
passed on both interpreters. All 53 bot modules were measured, including
830 branch outcomes. Four excluded lines belong to static type imports.
Tests and development scripts are outside this metric. The Telegram library
still warns about callback tracking with per-message mode disabled.

CI enforces 100% combined coverage for the full suite. Focused test runs
may omit the threshold. To check a committed change locally, generate the
JSON report above, then run these commands from the repository root.
Replace HEAD^ with the comparison commit for a larger change.

```bash
uv run --locked python scripts/check_changed_coverage.py HEAD^ htmlcov/coverage.json
uv run --locked python scripts/check_mutations.py
```

The audit rejects missing modules, uncovered code and runtime exclusions.
The diff check reports uncovered changed lines and branch origins. The
mutation check first runs unmodified controls. It then changes one decision
at a time in a temporary copy. All eight selected changes caused assertion
failures. They exercise vehicle and queue authorization, duplicate delivery,
consumption, cost, reminder deduplication and draft ownership. When a
refactor removes a mutation target, update its exact match and confirm the
test still detects the change. These eight probes sample critical behavior
and do not establish exhaustive correctness.

Local Python 3.15 results with 598 passing tests covered 100.00% of lines, 100.00% of branches and 100.00% combined.

## Documentation checks

The [documentation tests](../tests/test_documentation.py) compare the
published commands and language matrix with their registries. They also
check versioned examples, catalog pins and release headings. The
[configuration tests](../tests/test_config_contract.py) compare the
environment table with required fields and defaults.

Run `bash .github/scripts/check-docs.sh` after staging new Markdown files.
It checks tracked guides against the [index](README.md), lints Markdown
and resolves local links and anchors. Use `--external` separately to
check public URLs after publishing new tags.
