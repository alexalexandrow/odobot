# OdoBot roadmap

**Released through [v1.15.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.11).**
The main goal for v2 is
**TrueNAS Community catalog inclusion**. Submit the application with v2.0.0
and target v2.0.1 for the first catalog listing. [v1.12.x](#v112x--localization) shipped eight languages.
AI-assisted receipt entry remains planned for v2.8.

The [changelog](CHANGELOG.md) records shipped changes. Numbers in the planning
tables identify work items. Actual release tags may shift as fixes ship.

## v1.1.x · Reliability and independent releases

| Shipped | Outcome |
| --- | --- |
| v1.1.0 | Built-in group controls, queue reconciliation, retention, time zones and Docker health checks |
| v1.1.1–3 | Changelog, project identity and issue forms |
| v1.1.4–6 | Dependabot, Gitleaks and Trivy |
| v1.1.6.1–2 | Dependency compatibility checks and CI updates |
| v1.1.7–9 | GitHub Releases, verified AMD64 and ARM64 archives and a tested Custom App template |
| v1.1.9.1 | Narrow HTTPX compatibility exception for Dependabot |
| v1.1.10–14 | TrueNAS and HexOS guides, documentation cleanup and checks, private security reporting |

## v1.2.x · Platform and TrueNAS preparation

**Blocks A–E complete.** All 19 releases shipped. The [catalog draft](catalog/README.md)
is validated before image publication. A [TrueNAS SCALE 25.10.8 lab](docs/platform-regression.md)
confirmed offline installation, [Custom App migration](docs/installation/custom-app-migration.md),
redeployment and rollback. The [Custom App](docs/installation/truenas-scale.md)
remains the supported NAS installation path.

Before submission, verify the graphical installation flow, NFSv4 ACLs and
a live Telegram exchange with the release candidate. Track HexOS separately.

| IDs | Work | Acceptance check |
| --- | --- | --- |
| [1.2.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.0) · shipped | Versioned SQLite migrations | Upgrade twice and verify atomic rollback on failure. |
| [1.2.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.1) · shipped | Targeted preference updates | Preserve unrelated fields when changing vehicle or language. |
| [1.2.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.2) · shipped | Rollback compatibility | Run a 1.1 writer between two upgrades with a populated queue. |
| [1.2.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.3) · shipped | Configuration compatibility | Test legacy settings and document defaults and deprecation rules. |
| [1.2.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.4) · shipped | Offline diagnostics | Validate settings and round-trip scratch SQLite without touching bot data or the network. |
| [1.2.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.5) · shipped | UID/GID compatibility | Verify persistence under 568 and 10001. |
| [1.2.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.6) · shipped | Separate health checks | Reject missing or stale markers and isolate diagnostics from polling. |
| [1.2.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.7) · shipped | Storage checks | Exercise bind mounts, named volumes and read-only datasets. |
| [1.2.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.8) · shipped | Stable release tags | Enforce three canonical numeric components and preserve historical notes. |
| [1.2.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.9) · shipped | Immutable version tags | Verify existing platform digests and revision before reusing a published image. |
| [1.2.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.10) · shipped | Publication recovery | Resume a partial publication without moving newer aliases backwards. |
| [1.2.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.11) · shipped | Upgrade and retry tests | Rehearse interrupted publication and upgrade from the previous stable release. |
| [1.2.12](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.12) · shipped | Catalog metadata | Pin the catalog library and a released multi-platform image. |
| [1.2.13](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.13) · shipped | Settings form | Validate credentials, authorization, identity and storage settings. |
| [1.2.14](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.14) · shipped | Compose template | Separate production polling and CI diagnostics with synthetic credentials. |
| [1.2.15](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.15) · shipped | Catalog tests | Verify metadata, settings and rendered Compose before publishing images. |
| [1.2.16](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.16) · shipped | Catalog media | Prepare the icon and [illustrated examples](catalog/media/README.md) using synthetic data. |
| [1.2.17](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.17) · shipped | Custom App migration | Preserve identity, settings, preferences and queued records through rollback. |
| [1.2.18](https://github.com/alexalexandrow/odobot/releases/tag/v1.2.18) · shipped | Platform regression tests | Exercise storage, migration, recreation and recovery on disposable infrastructure. |

## v1.3.x · Telegram interface

**Blocks A–C complete.** All eight releases shipped. The [private menu](docs/commands.md#private-chat-menu)
and [group controls](docs/commands.md#groups) are covered by [dispatcher tests](tests/test_dispatch.py).
Localization moved to [v1.12.x](#v112x--localization).

### A · Commands and navigation

| Release | Deliverable | Acceptance check |
| --- | --- | --- |
| [1.3.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.0) · shipped | Telegram commands | Register commands from the same catalog as help. |
| [1.3.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.1) · shipped | Private chat menu | Open each main action without typing a command. |
| [1.3.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.2) · shipped | Navigation | Back and cancel leave no stale draft. |

### B · Vehicle and help

| Release | Deliverable | Acceptance check |
| --- | --- | --- |
| [1.3.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.3) · shipped | Vehicle overview | Show the selected vehicle, last reading and fill-up, including empty states. |
| [1.3.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.4) · shipped | Quick actions | Start fuel, service or mileage entry for the selected vehicle. |
| [1.3.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.5) · shipped | Interactive help | Reach examples for every supported command. |

### C · Group safety and regression tests

| Release | Deliverable | Acceptance check |
| --- | --- | --- |
| [1.3.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.6) · shipped | Group interactions | Apply sender and chat restrictions to buttons as well as messages. |
| [1.3.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.3.7) · shipped | Regression checks | Exercise English and Italian, guided entry, one-line commands and offline delivery. |

## v1.4.x · Record entry

**Blocks A–C complete.** All eleven releases shipped. See [draft recovery](docs/commands.md#recovering-a-draft)
and [corrections after submission](docs/record-corrections.md).

### A · Review before saving

| Release | Acceptance check |
| --- | --- |
| [1.4.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.0) · shipped | Bind a validated draft to one owner, private chat and vehicle. |
| [1.4.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.1) · shipped | Render a localized preview with date, units and all record fields. |
| [1.4.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.2) · shipped | Confirm once or discard without sending. Preserve group one-line commands. |
| [1.4.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.3) · shipped | Edit individual fields and validate again before confirmation. |

### B · Entry assistance

| Release | Acceptance check |
| --- | --- |
| [1.4.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.4) · shipped | Warn about lower mileage while allowing historical entries and meter changes. |
| [1.4.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.5) · shipped | Warn about matching remote and queued records before submission. |
| [1.4.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.6) · shipped | Offer optional defaults from vehicle history during guided input. |
| [1.4.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.7) · shipped | Show unit price for a fill-up without changing the saved total. |
| [1.4.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.8) · shipped | Support partial fill-ups in one-line commands. |

### C · Recovery and submitted records

| Release | Acceptance check |
| --- | --- |
| [1.4.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.9) · shipped | Restore unfinished private drafts after a restart without replaying writes. |
| [1.4.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.4.10) · shipped | Check API support, ownership and ambiguous writes before offering undo or edits. |

## v1.5.x · Personal settings

**Blocks A–C complete.** All ten releases shipped. See [personal settings](docs/commands.md#personal-settings),
[family access](docs/configuration.md#family-and-vehicle-access) and
[preference backups](docs/commands.md#export-and-restore).

### A · Personal settings

| Release | Acceptance check |
| --- | --- |
| [1.5.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.0) · shipped | Persist validated preferences independently for each Telegram user. |
| [1.5.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.1) · shipped | Open private settings, inspect values and restore defaults. |
| [1.5.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.2) · shipped | Save a favorite vehicle separately from the active selection and switch back on demand. |
| [1.5.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.3) · shipped | Choose personal unit labels without converting amounts. |
| [1.5.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.4) · shipped | Choose confirmation behavior and test two users across restarts. |

### B · Personal shortcuts

| Release | Acceptance check |
| --- | --- |
| [1.5.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.5) · shipped | Apply personal time zones to record dates and validation. |
| [1.5.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.6) · shipped | Pin favorite vehicle actions to the private menu. |

### C · Family access and portability

| Release | Acceptance check |
| --- | --- |
| [1.5.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.7) · shipped | Configure family chat membership and read-only or write access per group. |
| [1.5.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.8) · shipped | Enforce per-user vehicle permissions on selection, queries, writes and retries. |
| [1.5.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.5.9) · shipped | Export and restore validated personal preferences without transferring privileges. |

## v1.6.x · History and analytics

**Blocks A–C complete.** All eleven releases shipped. See [history and costs](docs/commands.md#history-and-costs).

### A · History and costs

| Release | Acceptance check |
| --- | --- |
| [1.6.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.0) · shipped | Browse authorized fuel, service and mileage history privately. |
| [1.6.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.1) · shipped | Total fuel purchases without mixing currencies. |
| [1.6.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.2) · shipped | Show maintenance costs separately. |
| [1.6.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.3) · shipped | Measure consumption between full tanks, accounting for partial and missed entries. |
| [1.6.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.4) · shipped | Calculate fuel cost per recorded distance over valid intervals. |

### B · Reporting

| Release | Acceptance check |
| --- | --- |
| [1.6.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.5) · shipped | Select a calendar month. |
| [1.6.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.6) · shipped | Select a calendar year. |
| [1.6.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.7) · shipped | Plot monthly spending by category. |
| [1.6.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.8) · shipped | Compare authorized vehicles without combining incompatible units. |

### C · Private exports

| Release | Acceptance check |
| --- | --- |
| [1.6.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.9) · shipped | Export spreadsheet-safe CSV by period. |
| [1.6.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.6.10) · shipped | Export a PDF summary with monthly breakdown and verify file delivery. |

## v1.7.x · Reminders and notifications

**Complete through v1.7.2.** See the [API review](docs/reminder-api.md).

### A · Reminder API

| Release | Acceptance check |
| --- | --- |
| [1.7.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.7.0) · shipped | List current date and odometer reminders and document the completion boundary. |

### B · Delivery

| Release | Acceptance check |
| --- | --- |
| [1.7.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.7.1) · shipped | Opt in privately per vehicle, snooze, check local dates and mileage, suppress duplicate alerts after restart. |

### C · Notification choices

| Release | Acceptance check |
| --- | --- |
| [1.7.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.7.2) · shipped | Offer quiet hours, opt-in previous-month summaries and outage or recovery notices. |

## v1.8.x · Candidate integrations

**Complete through v1.8.2.** See [integration decisions](docs/integrations.md).

### A · Record integrations

| Release | Acceptance check |
| --- | --- |
| [1.8.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.8.0) · shipped | Evaluate repair, expense and attachment support against the server contract and test safe read access. |

### B · Deployment and energy

| Release | Acceptance check |
| --- | --- |
| [1.8.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.8.1) · shipped | Assess multiple servers, EV charging and Home Assistant, with a reproducible isolation check. |

### C · Interaction and priorities

| Release | Acceptance check |
| --- | --- |
| [1.8.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.8.2) · shipped | Review webhooks and Telegram Mini Apps and rank all eight candidates by demand, API support and maintenance. |

## v1.9.x · Release preparation

**Complete through v1.9.2.** See [pre-submission checks](docs/release-readiness.md).

### A · Security and performance

| Release | Acceptance check |
| --- | --- |
| [1.9.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.9.0) · shipped | Audit runtime dependencies and authorization, measure subscription lookup and bound redundant API calls. |

### B · Upgrade compatibility

| Release | Acceptance check |
| --- | --- |
| [1.9.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.9.1) · shipped | Upgrade early 1.x data, roll back and re-upgrade while preserving queue state and modern user data. |

### C · Catalog evidence

| Release | Acceptance check |
| --- | --- |
| [1.9.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.9.2) · shipped | Validate the current TrueNAS library, refresh deployment guidance and assemble evidence and remaining live checks. |

## v1.10.x · Quality and test coverage

**Complete through block E (v1.10.22).** See [test results](docs/testing.md).

### A · Runtime and diagnostics

| Release | Acceptance check |
| --- | --- |
| [1.10.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.0) · shipped | Publish branch and line reports in CI. |
| [1.10.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.1) · shipped | Exercise startup and shutdown without live credentials. |
| [1.10.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.2) · shipped | Test storage diagnostics, signals and exit codes. |
| [1.10.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.3) · shipped | Verify scheduled work, cleanup and error handling. |

### B · Conversations

| Release | Acceptance check |
| --- | --- |
| [1.10.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.4) · shipped | Exercise fuel validation, corrections and cancellation. |
| [1.10.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.5) · shipped | Exercise service entry, recovery and invalid input. |
| [1.10.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.6) · shipped | Exercise mileage entry and cancellation. |
| [1.10.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.7) · shipped | Check vehicle selection and access boundaries. |
| [1.10.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.8) · shipped | Test personal settings and backup recovery. |

### C · Reliability and access

| Release | Acceptance check |
| --- | --- |
| [1.10.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.9) · shipped | Verify API errors, timeouts and malformed responses. |
| [1.10.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.10) · shipped | Cover retry boundaries and duplicate prevention. |
| [1.10.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.11) · shipped | Check revoked permissions and user isolation. |
| [1.10.12](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.12) · shipped | Test notification delivery failures and stale state. |
| [1.10.13](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.13) · shipped | Check corrupt data and database failure handling. |

### D · Analytics and boundaries

| Release | Acceptance check |
| --- | --- |
| [1.10.14](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.14) · shipped | Test numeric limits, mileage and costs. |
| [1.10.15](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.15) · shipped | Verify CSV and PDF failure handling. |
| [1.10.16](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.16) · shipped | Cover leap dates and clock changes. |
| [1.10.17](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.17) · shipped | Check invariants with generated inputs. |
| [1.10.18](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.18) · shipped | Audit residual coverage gaps. |

### E · Quality gates

| Release | Acceptance check |
| --- | --- |
| [1.10.19](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.19) · shipped | Enforce coverage floors and prevent regressions. |
| [1.10.20](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.20) · shipped | Check coverage of changed executable lines. |
| [1.10.21](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.21) · shipped | Test targeted mutations of critical decisions. |
| [1.10.22](https://github.com/alexalexandrow/odobot/releases/tag/v1.10.22) · shipped | Audit final results and record reproducible checks. |

## v1.11.x · OdoBot

**Blocks A–D complete.** [Localization](#v112x--localization) followed in v1.12.x.

[1.11.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.0)
introduces the OdoBot name across GitHub, GHCR, Telegram messages, PDF
reports and the TrueNAS package. See the [upgrade notes](README.md#updating-the-bot).

### A · Rights and distribution notices

**Block A complete.** The [distribution review](docs/license-audit.md) covers both architectures.
The runtime ships the [third-party notices](THIRD_PARTY_NOTICES.md) and original MIT text.

| Target | Acceptance check |
| --- | --- |
| [1.11.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.1) · shipped | Audit authorship, runtime wheels, bundled fonts, images and legacy release terms. |
| [1.11.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.2) · shipped | Preserve original MIT attribution and package third-party notices for both platforms. |

### B · Source access and licensing

**Block B complete.** The [license guide](README.md#license) covers source access,
modified deployments and the transition after 1.11.3.

| Target | Acceptance check |
| --- | --- |
| [1.11.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.3) · shipped | Add localized /license and /source commands with build-specific source access. |
| [1.11.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.4) · shipped | Adopt AGPL-3.0-only, verify source distribution and retain prior MIT rights. |

### C · Identity and maintenance

**Block C complete.** See [branding](BRANDING.md) and [historical references](docs/release-recovery.md#historical-references)
for the retained upstream branch and rollback images.

| Target | Acceptance check |
| --- | --- |
| [1.11.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.5) · shipped | Document use of the name and icon, attribution and independent forks. |
| [1.11.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.6) · shipped | Clean up stale references and inherited automation. Preserve upstream PR #15. |

### D · Contribution and independence

**Block D complete.** The [contribution guide](CONTRIBUTING.md) and [release verification](docs/release-readiness.md#independent-release-verification)
cover the tagged build, source, image comparison and rollback checks.

| Target | Acceptance check |
| --- | --- |
| [1.11.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.7) · shipped | Document architecture, contributions and release checks. |
| [1.11.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.11.8) · shipped | Verify independent builds, registry, notices, rollback and installation links. |

Leaving the GitHub fork network requires a separate owner decision.
The rename preserved the existing repository and history.

## v1.12.x · Localization

**Blocks A–D complete.** The [language matrix](docs/localization.md) covers all eight languages.
English is the fallback for unsupported Telegram language codes.
Use `/lang` to change the language for your account.

### A · Language infrastructure

**Block A complete.** CI validates each registered catalog before publication.

| Target | Acceptance check |
| --- | --- |
| [1.12.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.0) · shipped | Use one language registry for the selector, private and group callbacks, Telegram command descriptions and settings backups. Keep existing English and Italian choices valid. |
| [1.12.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.1) · shipped | Run CI for every registered locale. Reject missing, extra, empty or duplicate keys and incompatible placeholders. Verify English fallback. |

### B · Russian and Latvian

**Block B complete.** Russian and Latvian include guided answers and embedded PDF fonts.

| Target | Acceptance check |
| --- | --- |
| [1.12.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.2) · shipped | Russian (ru). Test Cyrillic text, guided input, typed да and нет, and private reports. |
| [1.12.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.3) · shipped | Latvian (lv). Test diacritics, guided input, typed jā and nē, and private reports. |

### C · Additional languages

**Block C complete.** Eight languages are available for private and group interactions.

| Target | Acceptance check |
| --- | --- |
| [1.12.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.4) · shipped | German (de). Verify long labels and typed ja and nein. |
| [1.12.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.5) · shipped | Polish (pl). Verify diacritics and typed tak and nie. |
| [1.12.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.6) · shipped | Spanish (es). Verify accents and typed sí and no. |
| [1.12.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.7) · shipped | French (fr). Verify apostrophes and typed oui and non. |

Each language release must pass the shared translation checks. Exercise
`/start`, `/help`, `/lang`, guided records, validation errors, confirmation,
notifications and PDF glyphs. Verify that changing one user's language
leaves another user's settings intact. Keep command names stable.

### D · Detection and regional formats

**Block D complete.** The final suite passed 823 tests, including private and group delivery,
backup restores, reports and localized validation.

| Target | Acceptance check |
| --- | --- |
| [1.12.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.8) · shipped | Initialize new users from Telegram language codes, including regional variants. Fall back to English. Preserve manual choices and existing profiles across restarts. |
| [1.12.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.9) · shipped | Localize displayed dates in messages and reports. Keep ISO dates in commands, storage, CSV and API requests. |
| [1.12.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.10) · shipped | Format displayed numbers and currency amounts by locale. Preserve configured units, currency, precision and machine-readable values. |
| [1.12.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.11) · shipped | Run the eight-language regression suite, including backup round trips and offline delivery. Publish the language matrix and contributor instructions. |
| [1.12.12](https://github.com/alexalexandrow/odobot/releases/tag/v1.12.12) · shipped | Update Hypothesis and Ruff for development and verify the full suite. |

Dependabot checks after all four blocks found no new alerts, pull requests or comments.

## v1.13.x · Documentation and catalog preparation

**Blocks A–D complete.** All 15 releases passed publication checks. No new
Dependabot alerts, pull requests or comments were found at the four block reviews.
The [documentation index](docs/README.md) is the starting point for operators.

### A · Documentation audit

**Block A complete.** See [test evidence](docs/testing.md#release-evidence) and [language handling](docs/architecture.md#language-selection-and-formatting).

| Target | Acceptance check |
| --- | --- |
| [1.13.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.0) · shipped | Audit upgrade instructions and separate current guidance from historical evidence. |
| [1.13.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.1) · shipped | Record versioned test, coverage and security results. |
| [1.13.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.2) · shipped | Trace localization and per-user settings through storage and delivery. |

### B · Operator guides

**Block B complete.** See the [command reference](docs/commands.md), [FAQ](docs/faq.md) and [backup procedure](docs/backup-restore.md).

| Target | Acceptance check |
| --- | --- |
| [1.13.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.3) · shipped | Start one bot against an existing server and verify connectivity. |
| [1.13.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.4) · shipped | Document every registered command and its scope. |
| [1.13.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.5) · shipped | Connect common questions to diagnostic steps. |
| [1.13.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.6) · shipped | Rehearse a stopped SQLite backup and restore. |
| [1.13.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.7) · shipped | Map data flows, retention and operator controls. |

### C · Project presentation

**Block C complete.** The [guide index](docs/README.md) and [documentation checks](docs/testing.md#documentation-checks) cover every tracked guide.

| Target | Acceptance check |
| --- | --- |
| [1.13.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.8) · shipped | Shorten the README and preserve links to detailed workflows. |
| [1.13.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.9) · shipped | Show localized interactions using synthetic data. |
| [1.13.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.10) · shipped | Index the guides by task and audience. |
| [1.13.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.11) · shipped | Check documentation against code in CI. |

### D · TrueNAS preparation

**Block D complete.** The [audit](docs/release-readiness.md) and [NAS worksheet](docs/nas-acceptance.md) identify the remaining field tests.

| Target | Acceptance check |
| --- | --- |
| [1.13.12](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.12) · shipped | Pin an available multi-platform image and validate the catalog draft. |
| [1.13.13](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.13) · shipped | Define acceptance tests for installation, migration and rollback. |
| [1.13.14](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.14) · shipped | Audit the documentation and list the remaining submission checks. |
| [1.13.15](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.15) · shipped | Build a shell-free Alpine runtime with patched SQLite for AMD64 and ARM64. Refresh packages on every release build. |

## v1.14.x · Container maintenance

See [container maintenance](docs/container-maintenance.md) for the runtime
decision, daily checks and signature verification. The v1.14.0 build stopped
before publication. Block A shipped in v1.14.1.

| Block | Target | Acceptance check |
| --- | --- | --- |
| A | [1.14.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.14.1) · shipped | Track the Python base digest and rebuild both platforms daily. Compare Alpine packages and scan candidates separately from published images. |
| B | [1.14.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.14.2) · shipped | Ship checksummed CycloneDX inventories for both platforms. Sign and verify the multi-platform index before advancing aliases. |
| C | [1.14.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.14.3) · shipped | Compare Alpine, Distroless and Wolfi runtimes. Enforce the minimal runtime and test SQLite, TLS and time zones on both architectures. |
| Maintenance | [1.14.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.14.4) · shipped | Update Hypothesis and Ruff and use stable Alpine SQLite on both platforms. |

## v1.15.x · Financial reports

[1.15.0](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.0) adds
[vehicle expenses](docs/commands.md#vehicle-expenses), purchase price,
monthly ownership averages, running costs per kilometre and private PDF reports.

- [1.15.1](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.1) Use post-purchase odometer readings for running, fuel and acquisition costs per kilometre. Flag incomplete mileage and resets.

- [1.15.2](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.2) Identify vehicles by name and registration in private reports, PDFs, history, cards, selectors and notifications. Keep plates out of group replies.

- [1.15.3](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.3) Show category shares within each currency, excluding the purchase price and avoiding undefined shares for zero totals.

- [1.15.4](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.4) Align financial amounts, highlight totals and keep short category charts together across PDF pages.

- [1.15.5](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.5) Chart monthly totals across expense categories per currency in financial PDFs and /report costs chart.

- [1.15.6](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.6) Add a category doughnut chart and percentage legend per currency to financial PDFs.

- [1.15.7](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.7) Compare recorded expenses by category and currency for two months or two years from a single set of records.

- [1.15.8](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.8) Show running costs with and without fuel, monthly and per kilometre. Compact PDF summaries and label both odometer readings.

- [1.15.9](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.9) Display the installed OdoBot version in the private main menu using the same offline release metadata as the source command.

- [1.15.10](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.10) Document TrueNAS Custom App updates and verify that SQLite settings and queued records survive a moving image tag, pinned rollback and redeployment.

- [1.15.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.11) Update ReportLab, Hypothesis and the TrueNAS catalog library. Pin the permissions helper reference to a specific revision.

## v2.0.x · TrueNAS Community catalog

These are bot versions. TrueNAS assigns a separate catalog package version.
Acceptance and timing depend on the catalog maintainers.

### v2.0.0 · Ready for integration and submission

- [ ] Publish the complete integration-ready bot image, checksums and guides.
- [ ] Verify a clean install, migration from Custom App, rollback, persistence
  and a real private Telegram exchange on a test NAS.
- [ ] Check for duplicate requests. Open the App Request for **v2.0.0** and
  submit the catalog PR after discussion. Link both here and include test results.

### v2.0.1 · Target first catalog listing

- [ ] Address review feedback and publish the verified v2.0.1 image.
- [ ] Update the proposed catalog entry to its exact digest and rerun the
  catalog tests. Confirm that the published entry uses bot v2.0.1.
- [ ] Mark inclusion complete only after merge, catalog publication and a
  successful installation from Discover Apps. Until then, keep the status
  pending and continue supporting Custom App installs. Verify HexOS separately.

## v2.8.x · AI and automation

The former v2.0 AI proposal moves here. Evaluate all three OCR options on
the same anonymized receipts. No provider has been chosen.

| Criterion | A · Local OCR | B · Separate AI service | C · Cloud AI |
| --- | --- | --- | --- |
| Processing on the NAS | Yes | Optional | No |
| Additional cloud transfer after Telegram | None | Optional | Required |
| NAS compute requirements | Medium to high | Low with a remote server | Low |
| API fees | None | Depends on implementation | Possible |
| Expected setup effort | Medium | High | Low |

Measure accuracy by field, response time, memory use and manual corrections.
Show extracted values, ask for missing mileage and require explicit confirmation
before saving. Keep manual entry available with AI disabled. Define image
retention and disclose data transfers before enabling a backend.

Later candidates include dashboard mileage photos, service invoices, voice
and natural-language input, consumption anomalies and maintenance suggestions.

## Keeping this plan current

Update the roadmap in the same change that delivers a milestone. Record the
actual version, link to the release once published and keep unfinished checks
visible. Record changes in scope here and implementation details in the changelog.
Review Dependabot results at the end of each block.
