# Changelog

This log covers the independent releases of OdoBot.
It follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and normally uses [Semantic Versioning](https://semver.org/).
Major releases may break compatibility, minor releases add compatible features,
and patches cover fixes, documentation and maintenance.

## [Unreleased]

## [1.15.11] - 2026-12-29

### Changed

- Update ReportLab to 5.2.0 for PDF reports ([#9](https://github.com/alexalexandrow/odobot/pull/9)) and Hypothesis to 6.179.0 for tests ([#8](https://github.com/alexalexandrow/odobot/pull/8)).
- Validate the TrueNAS Community draft against Apps Library 2.3.25.

### Fixed

- Link to the TrueNAS permissions helper at the tested revision so the reference survives library updates.
- Remove repeated digest prefixes from the container signature verification example.

[Compare with 1.15.10](https://github.com/alexalexandrow/odobot/compare/v1.15.10...v1.15.11)

## [1.15.10] - 2026-12-25

### Changed

- Document TrueNAS Custom App updates and verify that SQLite settings and queued records survive a moving image tag, pinned rollback and redeployment.

[Compare with 1.15.9](https://github.com/alexalexandrow/odobot/compare/v1.15.9...v1.15.10)

## [1.15.9] - 2026-12-25

### Changed

- Display the installed OdoBot version in the private main menu using the same offline release metadata as the source command.

[Compare with 1.15.8](https://github.com/alexalexandrow/odobot/compare/v1.15.8...v1.15.9)

## [1.15.8] - 2026-12-25

### Changed

- Show running costs with and without fuel, monthly and per kilometre. Compact PDF summaries and label both odometer readings.

[Compare with 1.15.7](https://github.com/alexalexandrow/odobot/compare/v1.15.7...v1.15.8)

## [1.15.7] - 2026-12-25

### Changed

- Compare recorded expenses by category and currency for two months or two years from a single set of records.

[Compare with 1.15.6](https://github.com/alexalexandrow/odobot/compare/v1.15.6...v1.15.7)

## [1.15.6] - 2026-12-25

### Changed

- Add a category doughnut chart and percentage legend per currency to financial PDFs.

[Compare with 1.15.5](https://github.com/alexalexandrow/odobot/compare/v1.15.5...v1.15.6)

## [1.15.5] - 2026-12-25

### Changed

- Chart monthly totals across expense categories per currency in financial PDFs and /report costs chart.

[Compare with 1.15.4](https://github.com/alexalexandrow/odobot/compare/v1.15.4...v1.15.5)

## [1.15.4] - 2026-12-25

### Changed

- Align financial amounts, highlight totals and keep short category charts together across PDF pages.

[Compare with 1.15.3](https://github.com/alexalexandrow/odobot/compare/v1.15.3...v1.15.4)

## [1.15.3] - 2026-12-25

### Changed

- Show category shares within each currency, excluding the purchase price and avoiding undefined shares for zero totals.

[Compare with 1.15.2](https://github.com/alexalexandrow/odobot/compare/v1.15.2...v1.15.3)

## [1.15.2] - 2026-12-25

### Changed

- Identify vehicles by name and registration in private reports, PDFs, history, cards, selectors and notifications. Keep plates out of group replies.

[Compare with 1.15.1](https://github.com/alexalexandrow/odobot/compare/v1.15.1...v1.15.2)

## [1.15.1] - 2026-12-25

### Changed

- Use post-purchase odometer readings for running, fuel and acquisition costs per kilometre. Flag incomplete mileage and resets.

[Compare with 1.15.0](https://github.com/alexalexandrow/odobot/compare/v1.15.0...v1.15.1)

## [1.15.0] - 2026-12-25

### Added

- Use `/report costs` for vehicle expenses by category and currency. Add a year or month to filter records.
- Show the profile purchase price and monthly ownership average in all-time reports. Running costs per month and kilometre exclude the purchase.
- Generate a protected financial PDF with monthly charts via `/report costs pdf` in private chats. All eight languages are supported.
- Mark unavailable ledgers and warn about supplies already included in other costs. No storage migration or new settings are required.

[Compare with 1.14.4](https://github.com/alexalexandrow/odobot/compare/v1.14.4...v1.15.0)

## [1.14.4] - 2026-12-21

### Changed

- Update Hypothesis from 6.170.44 to 6.177.1 and Ruff from 0.17.7 to 0.17.8 in [Dependabot PR #7](https://github.com/alexalexandrow/odobot/pull/7). Both tools are development dependencies.
- Use patched SQLite from Alpine 3.25 stable on both platforms. ARM64 moves from 3.55.0-r0 to 3.54.1-r1. The minimum package version check remains in place. No database schema or deployment settings changed.

[Compare with 1.14.3](https://github.com/alexalexandrow/odobot/compare/v1.14.3...v1.14.4)

## [1.14.3] - 2026-12-19

### Changed

- Check unprivileged execution, CA roots, time zones, SQLite WAL persistence and excluded tools in daily builds and release images on both architectures.

[Compare with 1.14.2](https://github.com/alexalexandrow/odobot/compare/v1.14.2...v1.14.3)

## [1.14.2] - 2026-12-19

### Changed

- Sign the verified image index with Cosign before alias updates. Attach a checksummed CycloneDX inventory for each scanned platform.

[Compare with 1.14.1](https://github.com/alexalexandrow/odobot/compare/v1.14.1...v1.14.2)

## [1.14.1] - 2026-12-19

### Changed

- Skip v1.14.0, whose build stopped before publication. Pass the Docker build context once for both release and daily builds.
- Record the Python base digest and rebuild both platforms daily. Compare Alpine package versions and scan disposable candidates without publishing them.

[Compare with 1.13.15](https://github.com/alexalexandrow/odobot/compare/v1.13.15...v1.14.1)

## [1.13.15] - 2026-12-19

### Changed

- Build a shell-free Alpine runtime with patched SQLite for AMD64 and ARM64. Refresh packages on every release build.

[Compare with 1.13.14](https://github.com/alexalexandrow/odobot/compare/v1.13.14...v1.13.15)

## [1.13.14] - 2026-12-16

### Changed

- Summarize the documentation, restore and catalog checks and keep live 2.0.0 acceptance and submission tasks explicitly pending.

[Compare with 1.13.13](https://github.com/alexalexandrow/odobot/compare/v1.13.13...v1.13.14)

## [1.13.13] - 2026-12-16

### Changed

- Add a test worksheet with expected results for GUI installation, ACLs, private Telegram delivery, persistence, migration and rollback.

[Compare with 1.13.12](https://github.com/alexalexandrow/odobot/compare/v1.13.12...v1.13.13)

## [1.13.12] - 2026-12-16

### Changed

- Pin the published 1.13.11 image index, refresh the upstream revision and library hash, and validate both storage modes against TrueNAS templates.

[Compare with 1.13.11](https://github.com/alexalexandrow/odobot/compare/v1.13.11...v1.13.12)

## [1.13.11] - 2026-12-16

### Changed

- Validate command coverage, supported languages, catalog pins, configuration defaults, release headings and guide navigation in CI.

[Compare with 1.13.10](https://github.com/alexalexandrow/odobot/compare/v1.13.10...v1.13.11)

## [1.13.10] - 2026-12-16

### Changed

- Group the documentation by installation, daily use, recovery, development and TrueNAS evaluation.

[Compare with 1.13.9](https://github.com/alexalexandrow/odobot/compare/v1.13.9...v1.13.10)

## [1.13.9] - 2026-12-16

### Changed

- Render sample conversations from synthetic data, including Russian and Latvian views of the same fuel record.

[Compare with 1.13.8](https://github.com/alexalexandrow/odobot/compare/v1.13.8...v1.13.9)

## [1.13.8] - 2026-12-16

### Changed

- Prioritize installation and everyday tasks. Move environment settings and delivery internals to their dedicated guides.

[Compare with 1.13.7](https://github.com/alexalexandrow/odobot/compare/v1.13.7...v1.13.8)

## [1.13.7] - 2026-12-16

### Changed

- Map Telegram, SQLite, LubeLogger and exported data to operator controls and retention behavior.

[Compare with 1.13.6](https://github.com/alexalexandrow/odobot/compare/v1.13.6...v1.13.7)

## [1.13.6] - 2026-12-16

### Changed

- Describe Docker and NAS backup boundaries, checksum verification, offline SQLite comparison and recovery without overwriting the original.

[Compare with 1.13.5](https://github.com/alexalexandrow/odobot/compare/v1.13.5...v1.13.6)

## [1.13.5] - 2026-12-16

### Changed

- Add an FAQ for installation, language selection, connectivity, missing records and shared deployments.

[Compare with 1.13.4](https://github.com/alexalexandrow/odobot/compare/v1.13.4...v1.13.5)

## [1.13.4] - 2026-12-16

### Changed

- Consolidate Telegram command syntax, private workflows, group limits and recovery examples in one reference.

[Compare with 1.13.3](https://github.com/alexalexandrow/odobot/compare/v1.13.3...v1.13.4)

## [1.13.3] - 2026-12-16

### Changed

- Add a private first-run guide with a read-only LubeLogger check and a safe stop command.

[Compare with 1.13.2](https://github.com/alexalexandrow/odobot/compare/v1.13.2...v1.13.3)

## [1.13.2] - 2026-12-16

### Changed

- Trace language detection, settings backups, message fallback and display formatting across Telegram, SQLite and exports.

[Compare with 1.13.1](https://github.com/alexalexandrow/odobot/compare/v1.13.1...v1.13.2)

## [1.13.1] - 2026-12-16

### Changed

- Record dated coverage counts and the runtime dependency audit. Preserve earlier performance measurements and explain scan thresholds.

[Compare with 1.13.0](https://github.com/alexalexandrow/odobot/compare/v1.13.0...v1.13.1)

## [1.13.0] - 2026-12-16

### Changed

- Clarify persistent settings, language selection and the scope of historical NAS tests. Map the documentation releases in the roadmap.

[Compare with 1.12.12](https://github.com/alexalexandrow/odobot/compare/v1.12.12...v1.13.0)

## [1.12.12] - 2026-12-14

### Changed

- Update Hypothesis from 6.170.35 to 6.170.44 and Ruff from 0.17.6 to 0.17.7 in [Dependabot PR #6](https://github.com/alexalexandrow/odobot/pull/6). Both are development tools. Runtime dependencies and deployment settings are unchanged.

[Compare with 1.12.11](https://github.com/alexalexandrow/odobot/compare/v1.12.11...v1.12.12)

## [1.12.11] - 2026-12-13

### Changed

- Test settings restore, invalid guided input, localized reports and machine-readable CSV across all eight languages. Document the language matrix and translation workflow.

[Compare with 1.12.10](https://github.com/alexalexandrow/odobot/compare/v1.12.10...v1.12.11)

## [1.12.10] - 2026-12-13

### Changed

- Localize thousands separators, decimals and currency placement in Telegram and PDF output without changing stored values or configured units.

[Compare with 1.12.9](https://github.com/alexalexandrow/odobot/compare/v1.12.9...v1.12.10)

## [1.12.9] - 2026-12-13

### Changed

- Format ISO dates and months for messages, previews, reminders and PDF charts while preserving command syntax, API values, storage and CSV.

[Compare with 1.12.8](https://github.com/alexalexandrow/odobot/compare/v1.12.8...v1.12.9)

## [1.12.8] - 2026-12-13

### Changed

- Initialize new authorized profiles from regional Telegram language tags, keep existing preferences and preserve manual overrides after restart.

[Compare with 1.12.7](https://github.com/alexalexandrow/odobot/compare/v1.12.7...v1.12.8)

## [1.12.7] - 2026-12-13

### Changed

- Provide French menus, accented labels, private reports and guided oui and non answers.

[Compare with 1.12.6](https://github.com/alexalexandrow/odobot/compare/v1.12.6...v1.12.7)

## [1.12.6] - 2026-12-13

### Changed

- Provide Spanish menus, reports, notifications and guided sí and no answers.

[Compare with 1.12.5](https://github.com/alexalexandrow/odobot/compare/v1.12.5...v1.12.6)

## [1.12.5] - 2026-12-13

### Changed

- Translate the interface, private reports and delivery notices into Polish with typed tak and nie.

[Compare with 1.12.4](https://github.com/alexalexandrow/odobot/compare/v1.12.4...v1.12.5)

## [1.12.4] - 2026-12-13

### Changed

- Provide German messages and typed ja and nein. Exercise private and group language changes with separate SQLite profiles and check button lengths.

[Compare with 1.12.3](https://github.com/alexalexandrow/odobot/compare/v1.12.3...v1.12.4)

## [1.12.3] - 2026-12-13

### Changed

- Translate the full catalog into Latvian, including guided jā and nē answers, notifications and PDF reports.

[Compare with 1.12.2](https://github.com/alexalexandrow/odobot/compare/v1.12.2...v1.12.3)

## [1.12.2] - 2026-12-13

### Changed

- Translate all 203 messages into Russian. Accept localized fuel answers and embed DejaVu Sans for multilingual PDF exports.

[Compare with 1.12.1](https://github.com/alexalexandrow/odobot/compare/v1.12.1...v1.12.2)

## [1.12.1] - 2026-12-13

### Changed

- Reject duplicate, missing, extra or blank messages, incompatible format fields and oversized command descriptions. Exercise English fallback.

[Compare with 1.12.0](https://github.com/alexalexandrow/odobot/compare/v1.12.0...v1.12.1)

## [1.12.0] - 2026-12-13

### Changed

- Use a single registry for Telegram commands, selection, group callbacks, translation loading and portable settings.

[Compare with 1.11.8](https://github.com/alexalexandrow/odobot/compare/v1.11.8...v1.12.0)

## [1.11.8] - 2026-12-13

### Changed

- Compare application files, notices and locked metadata in both reloaded images with the tagged source archive. Document independent release and installation checks.

[Compare with 1.11.7](https://github.com/alexalexandrow/odobot/compare/v1.11.7...v1.11.8)

## [1.11.7] - 2026-12-13

### Changed

- Document Telegram dispatch, personal context, reporting, notifications and maintainer checks.

[Compare with 1.11.6](https://github.com/alexalexandrow/odobot/compare/v1.11.6...v1.11.7)

## [1.11.6] - 2026-12-13

### Changed

- Remove inherited IDE hooks and document the branch review and legacy image pins required for NAS regression tests.

[Compare with 1.11.5](https://github.com/alexalexandrow/odobot/compare/v1.11.5...v1.11.6)

## [1.11.5] - 2026-12-13

### Changed

- Provide icon and naming guidance for installations, documentation and independent distributions.

[Compare with 1.11.4](https://github.com/alexalexandrow/odobot/compare/v1.11.4...v1.11.5)

## [1.11.4] - 2026-12-13

### Changed

- Distribute OdoBot under AGPL-3.0-only starting with this release. Preserve the MIT notice for inherited code and the terms of earlier releases. Use /source for matching sources.

[Compare with 1.11.3](https://github.com/alexalexandrow/odobot/compare/v1.11.3...v1.11.4)

## [1.11.3] - 2026-12-13

### Changed

- Add localized /source and /license links and a checksummed source archive built from the release commit.

[Compare with 1.11.2](https://github.com/alexalexandrow/odobot/compare/v1.11.2...v1.11.3)

## [1.11.2] - 2026-12-13

### Changed

- Ship the original MIT notice, third-party inventory and locked source references in both runtime images.

[Compare with 1.11.1](https://github.com/alexalexandrow/odobot/compare/v1.11.1...v1.11.2)

## [1.11.1] - 2026-12-13

### Changed

- Review fork provenance, application licensing and bundled notices in both Linux images.

[Compare with 1.11.0](https://github.com/alexalexandrow/odobot/compare/v1.11.0...v1.11.1)

## [1.11.0] - 2026-12-13

### Changed

- OdoBot is the new name of LubeLogger Telegram Bot. Use
  `ghcr.io/alexalexandrow/odobot:v1.11.0` for AMD64 and ARM64.
- Updated Telegram greetings and help, PDF reports, TrueNAS catalog draft,
  Compose examples, project metadata and release archive names.

### Upgrade

- Stop the existing bot, back up its data and change only the image reference.
  Keep the original Compose project, service, volume, dataset, UID/GID and
  token. New templates use service `odobot` and volume `odobot_data`.
- Old registry tags stay available for rollback. Use the new package for updates.

[Compare with 1.10.22](https://github.com/alexalexandrow/odobot/compare/v1.10.22...v1.11.0)

## [1.10.22] - 2026-12-13

### Added

- Require every Python module in bot to appear in the report and reject runtime exclusions outside type-only imports. Add negative tests for gaps and unreported modules.

[Compare with 1.10.21](https://github.com/alexalexandrow/odobot/compare/v1.10.21...v1.10.22)

## [1.10.21] - 2026-12-13

### Added

- Run a clean control and require assertion failures for eight isolated mutations covering permissions, queue replay, cost, consumption, reminders and draft ownership.

[Compare with 1.10.20](https://github.com/alexalexandrow/odobot/compare/v1.10.20...v1.10.21)

## [1.10.20] - 2026-12-13

### Added

- Identify uncovered statements and branches in added or modified bot code and reject changed modules absent from the coverage report.

[Compare with 1.10.19](https://github.com/alexalexandrow/odobot/compare/v1.10.19...v1.10.20)

## [1.10.19] - 2026-12-13

### Added

- Require 100 percent combined statement and branch coverage on both CI interpreters, including release checks.

[Compare with 1.10.18](https://github.com/alexalexandrow/odobot/compare/v1.10.18...v1.10.19)

## [1.10.18] - 2026-12-13

### Added

- Exercise CLI exits, recovery prompts, ownership checks, safe menu fallbacks, long messages and heartbeat failures. Verify full line and branch coverage on Python 3.11 and 3.15.

[Compare with 1.10.17](https://github.com/alexalexandrow/odobot/compare/v1.10.17...v1.10.18)

## [1.10.17] - 2026-12-13

### Added

- Check currency conservation, partial charge aggregation and formula escaping with Hypothesis.

[Compare with 1.10.16](https://github.com/alexalexandrow/odobot/compare/v1.10.16...v1.10.17)

## [1.10.16] - 2026-12-13

### Added

- Cover leap centuries, incomplete date options, spring and autumn transitions and scoped personal calendars.

[Compare with 1.10.15](https://github.com/alexalexandrow/odobot/compare/v1.10.15...v1.10.16)

## [1.10.15] - 2026-12-13

### Added

- Verify PDF pagination and the page ceiling, CSV overflow, private-only exports, empty history and malformed server replies.

[Compare with 1.10.14](https://github.com/alexalexandrow/odobot/compare/v1.10.14...v1.10.15)

## [1.10.14] - 2026-12-13

### Added

- Exercise exact decimal limits, missing costs, zero totals, invalid unit labels, period arguments and history rendering.

[Compare with 1.10.13](https://github.com/alexalexandrow/odobot/compare/v1.10.13...v1.10.14)

## [1.10.13] - 2026-12-13

### Added

- Include preferences, drafts and subscriptions in migration fingerprints. Isolate malformed subscriptions and verify SQLite integrity errors.

[Compare with 1.10.12](https://github.com/alexalexandrow/odobot/compare/v1.10.12...v1.10.13)

## [1.10.12] - 2026-12-13

### Added

- Check stale subscriptions, concurrent opt-out, failed sends, per-recipient retries and redacted failures.

[Compare with 1.10.11](https://github.com/alexalexandrow/odobot/compare/v1.10.11...v1.10.12)

## [1.10.11] - 2026-12-13

### Added

- Test revoked vehicle access, stale confirmation attempts, rejected reviews and bounded user-scoped group choices.

[Compare with 1.10.10](https://github.com/alexalexandrow/odobot/compare/v1.10.10...v1.10.11)

## [1.10.10] - 2026-12-13

### Added

- Verify timeout recovery without duplicate writes, malformed queue isolation, single owner notification and record fingerprints.

[Compare with 1.10.9](https://github.com/alexalexandrow/odobot/compare/v1.10.9...v1.10.10)

## [1.10.9] - 2026-12-13

### Added

- Handle infinite odometer values during history sorting and test timeouts, malformed responses, credential pairing and log redaction.

[Compare with 1.10.8](https://github.com/alexalexandrow/odobot/compare/v1.10.8...v1.10.9)

## [1.10.8] - 2026-12-13

### Added

- Test menu navigation, invalid time zones, stale favorite buttons and removal of inaccessible vehicles from exports.

[Compare with 1.10.7](https://github.com/alexalexandrow/odobot/compare/v1.10.7...v1.10.8)

## [1.10.7] - 2026-12-13

### Added

- Verify empty and inaccessible vehicle lists, deleted entries, server rejection and the offline selection fallback.

[Compare with 1.10.6](https://github.com/alexalexandrow/odobot/compare/v1.10.6...v1.10.7)

## [1.10.6] - 2026-12-13

### Added

- Exercise mileage retries, rejected commands and vehicle override cleanup on cancellation.

[Compare with 1.10.5](https://github.com/alexalexandrow/odobot/compare/v1.10.5...v1.10.6)

## [1.10.5] - 2026-12-13

### Added

- Check malformed commands, empty descriptions, non-finite prices, invalid drafts, rejected writes and cancellation.

[Compare with 1.10.4](https://github.com/alexalexandrow/odobot/compare/v1.10.4...v1.10.5)

## [1.10.4] - 2026-12-13

### Added

- Verify invalid readings, repeated prompts, cancellation, stale callbacks, draft validation and rejected submissions.

[Compare with 1.10.3](https://github.com/alexalexandrow/odobot/compare/v1.10.3...v1.10.4)

## [1.10.3] - 2026-12-13

### Added

- Verify retention policy, job registration, missing schedulers, safe error messages and continued delivery after Telegram failures.

[Compare with 1.10.2](https://github.com/alexalexandrow/odobot/compare/v1.10.2...v1.10.3)

## [1.10.2] - 2026-12-13

### Added

- Check storage exit codes, reserved paths, heartbeat refresh after timeout and cleanup on termination.

[Compare with 1.10.1](https://github.com/alexalexandrow/odobot/compare/v1.10.1...v1.10.2)

## [1.10.1] - 2026-12-13

### Added

- Exercise application initialization, SQLite state, invalid configuration, token rejection and shutdown with local fixtures.

[Compare with 1.10.0](https://github.com/alexalexandrow/odobot/compare/v1.10.0...v1.10.1)

## [1.10.0] - 2026-12-13

### Added

- Measure lines and branches on both CI interpreters and retain HTML and JSON reports for fourteen days.

[Compare with 1.9.2](https://github.com/alexalexandrow/odobot/compare/v1.9.2...v1.10.0)

## [1.9.2] - 2026-12-13

### Added

- Require all eight rendered Compose configurations and report the catalog revision, library, rejected cases and tested candidate digest in GitHub Actions.

[Compare with 1.9.1](https://github.com/alexalexandrow/odobot/compare/v1.9.1...v1.9.2)

## [1.9.1] - 2026-12-13

### Added

- Exercise v1.0.0 and v1.1.14 SQLite upgrades locally. Require preferences, drafts, notification targets and queue state to survive release rollback tests.

[Compare with 1.9.0](https://github.com/alexalexandrow/odobot/compare/v1.9.0...v1.9.1)

## [1.9.0] - 2026-12-13

### Added

- Use indexed subscription lookups and reuse successful per-vehicle reminder reads within a poll after authorization. Include a disposable SQLite benchmark.

[Compare with 1.8.2](https://github.com/alexalexandrow/odobot/compare/v1.8.2...v1.9.0)

## [1.8.2] - 2026-12-13

### Added

- Collect optional integration and usage frequency choices in the public feature request form to inform future decisions.

[Compare with 1.8.1](https://github.com/alexalexandrow/odobot/compare/v1.8.1...v1.8.2)

## [1.8.1] - 2026-12-13

### Added

- Include an optional Home Assistant health sensor example and regression tests for separate SQLite deployments and kWh intervals.

[Compare with 1.8.0](https://github.com/alexalexandrow/odobot/compare/v1.8.0...v1.8.1)

## [1.8.0] - 2026-12-13

### Added

- Browse repair and tax entries for the selected vehicle without exposing notes or attachments. Filter mismatched vehicle IDs from history and reports.

[Compare with 1.7.2](https://github.com/alexalexandrow/odobot/compare/v1.7.2...v1.8.0)

## [1.7.2] - 2026-12-13

### Added

- Choose local quiet hours, previous-month reports and API failure or recovery notices per subscribed vehicle.

[Compare with 1.7.1](https://github.com/alexalexandrow/odobot/compare/v1.7.1...v1.7.2)

## [1.7.1] - 2026-12-13

### Added

- Subscribe per vehicle with /reminders on, off or snooze HOURS. Local deadlines and remaining mileage drive private alerts with persistent duplicate suppression.

[Compare with 1.7.0](https://github.com/alexalexandrow/odobot/compare/v1.7.0...v1.7.1)

## [1.7.0] - 2026-12-13

### Added

- Read current reminders with /reminders for the active vehicle and show due status. Document why a changed reminder cannot prove service completion.

[Compare with 1.6.10](https://github.com/alexalexandrow/odobot/compare/v1.6.10...v1.7.0)

## [1.6.10] - 2026-12-13

### Added

- Generate in-memory PDF summaries with monthly fuel and service bars, currency separation and pagination. Deliver them through /export pdf in private chats.

[Compare with 1.6.9](https://github.com/alexalexandrow/odobot/compare/v1.6.9...v1.6.10)

## [1.6.9] - 2026-12-13

### Added

- Export fuel and maintenance rows for all dates, a year or a month. Guard spreadsheet cells, enforce vehicle permissions and deliver protected documents in private only.

[Compare with 1.6.8](https://github.com/alexalexandrow/odobot/compare/v1.6.8...v1.6.9)

## [1.6.8] - 2026-12-13

### Added

- Compare two allowed vehicles for the same period without changing selection. Keep currencies, measurements and results separate.

[Compare with 1.6.7](https://github.com/alexalexandrow/odobot/compare/v1.6.7...v1.6.8)

## [1.6.7] - 2026-12-13

### Added

- Render compact Telegram bar charts with independent scales for each category and currency. Default to the current personal calendar year.

[Compare with 1.6.6](https://github.com/alexalexandrow/odobot/compare/v1.6.6...v1.6.7)

## [1.6.6] - 2026-12-13

### Added

- Accept /report YYYY and keep totals and interval calculations inside that calendar year.

[Compare with 1.6.5](https://github.com/alexalexandrow/odobot/compare/v1.6.5...v1.6.6)

## [1.6.5] - 2026-12-13

### Added

- Filter /report by YYYY-MM. Validate calendar boundaries including leap years and use only intervals inside the selected period.

[Compare with 1.6.4](https://github.com/alexalexandrow/odobot/compare/v1.6.4...v1.6.5)

## [1.6.4] - 2026-12-13

### Added

- Divide known fuel costs by their complete interval distance, excluding the opening purchase and intervals with missing costs.

[Compare with 1.6.3](https://github.com/alexalexandrow/odobot/compare/v1.6.3...v1.6.4)

## [1.6.3] - 2026-12-13

### Added

- Use weighted full-tank intervals including partial purchases. Break the calculation at missed entries, incompatible units and mileage resets.

[Compare with 1.6.2](https://github.com/alexalexandrow/odobot/compare/v1.6.2...v1.6.3)

## [1.6.2] - 2026-12-13

### Added

- Include maintenance records in private reports with separate category and currency totals.

[Compare with 1.6.1](https://github.com/alexalexandrow/odobot/compare/v1.6.1...v1.6.2)

## [1.6.1] - 2026-12-13

### Added

- Add a private /report with exact decimal fuel spending by currency and a count of malformed or unavailable costs.

[Compare with 1.6.0](https://github.com/alexalexandrow/odobot/compare/v1.6.0...v1.6.1)

## [1.6.0] - 2026-12-13

### Added

- Browse the active vehicle with /history fuel, service or odo and an optional page number. Enforce vehicle permissions before loading data.

[Compare with 1.5.9](https://github.com/alexalexandrow/odobot/compare/v1.5.9...v1.6.0)

## [1.5.9] - 2026-12-13

### Added

- Export a portable settings command. Validate language, preferences and favorite access before confirmation and again before committing the restore. Keep operator policies, credentials and active selection separate.

[Compare with 1.5.8](https://github.com/alexalexandrow/odobot/compare/v1.5.8...v1.5.9)

## [1.5.8] - 2026-12-13

### Added

- Apply optional VEHICLE_ACCESS restrictions to selection, history, overrides, drafts, favorites and submissions. Hold revoked queue entries without contacting LubeLogger or spending retries.

[Compare with 1.5.7](https://github.com/alexalexandrow/odobot/compare/v1.5.7...v1.5.8)

## [1.5.7] - 2026-12-13

### Added

- Add optional FAMILY_GROUPS membership rules that narrow existing user and chat allowlists. Family groups default to read-only records unless explicitly enabled for writing.

[Compare with 1.5.6](https://github.com/alexalexandrow/odobot/compare/v1.5.6...v1.5.7)

## [1.5.6] - 2026-12-13

### Added

- Pin fuel, service and odometer shortcuts in a personal order, display the bound vehicle ID and refuse outdated shortcuts after a vehicle switch.

[Compare with 1.5.5](https://github.com/alexalexandrow/odobot/compare/v1.5.5...v1.5.6)

## [1.5.5] - 2026-12-13

### Added

- Select a time zone under Settings or send /settings tz with an IANA name. Scope calendar defaults and future-date validation to one update, including across midnight.

[Compare with 1.5.4](https://github.com/alexalexandrow/odobot/compare/v1.5.4...v1.5.5)

## [1.5.4] - 2026-12-13

### Added

- Keep full review by default. Allow direct private submissions only when the user opted in and all advisory checks passed. Test isolation across two users and SQLite reopen.

[Compare with 1.5.3](https://github.com/alexalexandrow/odobot/compare/v1.5.3...v1.5.4)

## [1.5.3] - 2026-12-13

### Added

- Cycle personal display labels under Settings. Load them separately for each Telegram update and preserve source values in LubeLogger.

[Compare with 1.5.2](https://github.com/alexalexandrow/odobot/compare/v1.5.2...v1.5.3)

## [1.5.2] - 2026-12-13

### Added

- Pin the active vehicle, switch temporarily and return to the favorite after checking that it still exists. Clearing a favorite leaves the active selection intact.

[Compare with 1.5.1](https://github.com/alexalexandrow/odobot/compare/v1.5.1...v1.5.2)

## [1.5.1] - 2026-12-13

### Added

- Open personal settings from /settings or the main menu. Review display labels, choose language and confirm a reset while preserving the active vehicle and language.

[Compare with 1.5.0](https://github.com/alexalexandrow/odobot/compare/v1.5.0...v1.5.1)

## [1.5.0] - 2026-12-13

### Added

- Store independent user preferences in SQLite with strict validation and safe defaults. Keep language and active vehicle writes compatible with older clients.

[Compare with 1.4.10](https://github.com/alexalexandrow/odobot/compare/v1.4.10...v1.5.0)

## [1.4.10] - 2026-12-13

### Added

- Include a vehicle and date in private receipts. Keep remote edits and undo disabled without verified ownership and test stale buttons after successful and reconciled writes.

[Compare with 1.4.9](https://github.com/alexalexandrow/odobot/compare/v1.4.9...v1.4.10)

## [1.4.9] - 2026-12-13

### Added

- Persist guided steps and reviews in an additive SQLite table. Use /resume to restore the next question or a fresh preview. Consume each review token atomically before delivery.

[Compare with 1.4.8](https://github.com/alexalexandrow/odobot/compare/v1.4.8...v1.4.9)

## [1.4.8] - 2026-12-13

### Added

- Parse and format --partial independently of --missed, the date and vehicle overrides. Include the option in English and Italian help.

[Compare with 1.4.7](https://github.com/alexalexandrow/odobot/compare/v1.4.7...v1.4.8)

## [1.4.7] - 2026-12-13

### Added

- Calculate price per configured volume unit to three decimal places. Preserve the submitted total and quantity.

[Compare with 1.4.6](https://github.com/alexalexandrow/odobot/compare/v1.4.6...v1.4.7)

## [1.4.6] - 2026-12-13

### Added

- Show the latest reading for the selected or overridden vehicle in all three guided flows. Reuse it only on an explicit equals sign response.

[Compare with 1.4.5](https://github.com/alexalexandrow/odobot/compare/v1.4.5...v1.4.6)

## [1.4.5] - 2026-12-13

### Added

- Check for matching LubeLogger records and pending entries scoped to the submitting user and vehicle. Report unavailable history checks without blocking offline entry.

[Compare with 1.4.4](https://github.com/alexalexandrow/odobot/compare/v1.4.4...v1.4.5)

## [1.4.4] - 2026-12-13

### Added

- Check private drafts against the latest odometer reading with a bounded wait. Allow explicit confirmation after a meter replacement or for earlier records.

[Compare with 1.4.3](https://github.com/alexalexandrow/odobot/compare/v1.4.3...v1.4.4)

## [1.4.3] - 2026-12-13

### Added

- Edit numbers, dates and descriptions or toggle fuel flags. Each successful edit replaces the review token so previous confirmations cannot submit the draft.

[Compare with 1.4.2](https://github.com/alexalexandrow/odobot/compare/v1.4.2...v1.4.3)

## [1.4.2] - 2026-12-13

### Added

- Review and confirm private guided and one-line submissions. Bind each confirmation to a single message and reject repeated or unrelated taps. Group one-line writes remain direct.

[Compare with 1.4.1](https://github.com/alexalexandrow/odobot/compare/v1.4.1...v1.4.2)

## [1.4.1] - 2026-12-13

### Added

- Format draft fields, vehicle ID, date, display units and fuel flags in English and Italian for the upcoming confirmation screen.

[Compare with 1.4.0](https://github.com/alexalexandrow/odobot/compare/v1.4.0...v1.4.1)

## [1.4.0] - 2026-12-13

### Added

- Bind validated records to an owner, private chat and vehicle with a unique review token. Round-trip all three record types without submitting them.

[Compare with 1.3.7](https://github.com/alexalexandrow/odobot/compare/v1.3.7...v1.4.0)

## [1.3.7] - 2026-12-13

### Added

- Follow English and Italian keyboards through online entry and cancellation. Exercise all three record types via guided and one-line group entry, SQLite recovery, vehicle changes, retries and localized notifications.

[Compare with 1.3.6](https://github.com/alexalexandrow/odobot/compare/v1.3.6...v1.3.7)

## [1.3.6] - 2026-12-13

### Added

- Limit group language and vehicle buttons to the original requester, message, chat and displayed choices. Consume successful selections once and expire pending prompts after 15 minutes.

[Compare with 1.3.5](https://github.com/alexalexandrow/odobot/compare/v1.3.5...v1.3.6)

## [1.3.5] - 2026-12-13

### Added

- Browse examples and practical tips for all eleven commands in private chats. Return to the command list without submitting example data.

[Compare with 1.3.4](https://github.com/alexalexandrow/odobot/compare/v1.3.4...v1.3.5)

## [1.3.4] - 2026-12-12

### Added

- Start guided fuel, service and odometer entry from My vehicle, pin the selected vehicle to the draft and reject actions from a previous selection.

[Compare with 1.3.3](https://github.com/alexalexandrow/odobot/compare/v1.3.3...v1.3.4)

## [1.3.3] - 2026-12-12

### Added

- Show the selected vehicle, latest odometer reading and fill-up in a private card. Keep available history visible when one request fails and offer vehicle selection when needed.

[Compare with 1.3.2](https://github.com/alexalexandrow/odobot/compare/v1.3.2...v1.3.3)

## [1.3.2] - 2026-12-12

### Added

- Keep one active guided flow, exit cleanly on navigation or cancellation and reject fuel answers from superseded prompts. Add dispatcher tests with a local Telegram transport.

[Compare with 1.3.1](https://github.com/alexalexandrow/odobot/compare/v1.3.1...v1.3.2)

## [1.3.1] - 2026-12-12

### Added

- Open vehicle selection, recent fuel and odometer records, status, queue, language and help from the private /start keyboard in English and Italian.

[Compare with 1.3.0](https://github.com/alexalexandrow/odobot/compare/v1.3.0...v1.3.1)

## [1.3.0] - 2026-12-12

### Added

- Register default English and Italian Telegram commands from the help catalog at startup. A Telegram registration failure leaves polling available.

[Compare with 1.2.18](https://github.com/alexalexandrow/odobot/compare/v1.2.18...v1.3.0)

## [1.2.18] - 2026-12-12

### Added

- Recreate both catalog storage variants before promoting images. Compare a populated Custom App dataset with its clone and verify rollback using v1.2.16. Record the offline TrueNAS SCALE 25.10.8 lab results and pin the catalog draft to the tested v1.2.17 image.

[Compare with 1.2.17](https://github.com/alexalexandrow/odobot/compare/v1.2.17...v1.2.18)

## [1.2.17] - 2026-12-12

### Added

- Guide migration on a stopped dataset clone and compare preferences, queue contents and retries on temporary SQLite copies. Support WAL recovery, reject unsupported schemas and keep record contents out of the report.

[Compare with 1.2.16](https://github.com/alexalexandrow/odobot/compare/v1.2.16...v1.2.17)

## [1.2.16] - 2026-12-12

### Added

- Prepare the project icon and two illustrated conversations for catalog review. Generate examples from English message templates with fictional mileage and costs.

[Compare with 1.2.15](https://github.com/alexalexandrow/odobot/compare/v1.2.15...v1.2.16)

## [1.2.15] - 2026-12-12

### Added

- Validate the package and eight Compose variants with pinned TrueNAS tools. Reject 21 invalid settings, check upstream weekly and run the offline AMD64 candidate in a read-only Actions job before publishing Docker tags.

[Compare with 1.2.14](https://github.com/alexalexandrow/odobot/compare/v1.2.14...v1.2.15)

## [1.2.14] - 2026-12-12

### Added

- Render polling and network-isolated diagnostics with separate health checks. Select only active credentials, restrict extra settings and keep the permissions helper scoped to managed storage.

[Compare with 1.2.13](https://github.com/alexalexandrow/odobot/compare/v1.2.13...v1.2.14)

## [1.2.13] - 2026-12-12

### Added

- Define private credentials and conditional authentication fields, Telegram access controls, numeric identity, storage and resource settings in the catalog draft. Limit extra variables to display, retention and retry options.

[Compare with 1.2.12](https://github.com/alexalexandrow/odobot/compare/v1.2.12...v1.2.13)

## [1.2.12] - 2026-12-12

### Added

- Stage the catalog package with a pinned TrueNAS library, generated listing and verified multi-platform v1.2.11 image. Custom App remains the supported installation path.

[Compare with 1.2.11](https://github.com/alexalexandrow/odobot/compare/v1.2.11...v1.2.12)

## [1.2.11] - 2026-12-12

### Changed

- Exercise previous-version upgrade, rollback and restore alongside the v1.1.14 baseline. Rehearse interrupted alias promotion and draft uploads offline and verify digest reuse without rebuilding.

[Compare with 1.2.10](https://github.com/alexalexandrow/odobot/compare/v1.2.10...v1.2.11)

## [1.2.10] - 2026-12-12

### Changed

- Serialize publication across release tags. Promote each Docker alias independently by numeric version, verify its index and preserve newer GitHub Latest releases. Resume only drafts owned by the release bot.

[Compare with 1.2.9](https://github.com/alexalexandrow/odobot/compare/v1.2.9...v1.2.10)

## [1.2.9] - 2026-12-12

### Changed

- Resolve both Linux platforms and verify configuration digests and commit labels before reuse. Rebuild only on confirmed manifest absence, rescan original images on retry and verify the published platform digests.

[Compare with 1.2.8](https://github.com/alexalexandrow/odobot/compare/v1.2.8...v1.2.9)

## [1.2.8] - 2026-12-12

### Changed

- Require canonical vMAJOR.MINOR.PATCH tags for publication. Preserve access to changelog entries for the three historical four-part releases.

[Compare with 1.2.7](https://github.com/alexalexandrow/odobot/compare/v1.2.7...v1.2.8)

## [1.2.7] - 2026-12-12

### Added

- Test bind mounts and fresh Docker volumes for both supported identities before publishing. Verify persistence across containers and require a specific storage error on read-only mounts.

[Compare with 1.2.6](https://github.com/alexalexandrow/odobot/compare/v1.2.6...v1.2.7)

## [1.2.6] - 2026-12-12

### Added

- Check continuous offline diagnostics with python -m bot.selfcheck --health. Validate marker freshness and ownership, verify cleanup on termination and keep production polling health independent.

[Compare with 1.2.5](https://github.com/alexalexandrow/odobot/compare/v1.2.5...v1.2.6)

## [1.2.5] - 2026-12-12

### Added

- Verify SQLite ownership, persistence across containers, offline diagnostics and mocked polling under 568:568 and 10001:10001 before release. Document dataset access while preserving the Custom App default.

[Compare with 1.2.4](https://github.com/alexalexandrow/odobot/compare/v1.2.4...v1.2.5)

## [1.2.4] - 2026-12-12

### Added

- Run python -m bot.selfcheck --once to validate settings and test a temporary SQLite database in the target directory. The release check disables networking and uses synthetic credentials.

[Compare with 1.2.3](https://github.com/alexalexandrow/odobot/compare/v1.2.3...v1.2.4)

## [1.2.3] - 2026-12-12

### Added

- Test the original v1.0.0 environment template, minimal settings, authentication and environment overrides against current defaults.
- Document upgrade defaults and deprecation rules. Include optional Basic Auth fields in the example and check coverage of all 17 settings.

[Compare with 1.2.2](https://github.com/alexalexandrow/odobot/compare/v1.2.2...v1.2.3)

## [1.2.2] - 2026-12-12

### Added

- Before publishing images, the release job now runs an offline SQLite round trip
  between v1.1.14 and the AMD64 candidate. It checks user changes made during
  rollback, queue states and retry counts, and database integrity at each step.

[Compare with 1.2.1](https://github.com/alexalexandrow/odobot/compare/v1.2.1...v1.2.2)

## [1.2.1] - 2026-12-12

### Fixed

- Changing the active vehicle or language now updates only that preference
  and its timestamp. Other columns remain intact. No schema change is required.

[Compare with 1.2.0](https://github.com/alexalexandrow/odobot/compare/v1.2.0...v1.2.1)

## [1.2.0] - 2026-12-12

### Upgrade

Stop the old bot and back up the complete data directory. Startup now adopts
the existing 1.1 SQLite schema as revision 1. Pending migrations run in a
single transaction. Unsupported schema versions stop startup before delivery.

### Added

- A project roadmap and a technical review of the proposed TrueNAS Community catalog integration.

### Changed

- Set v2.0.0 as the TrueNAS submission milestone and v2.0.1 as the target
  catalog debut. Moved localization to v2.5 and AI-assisted entry to v2.8.

- Added Docker Compose installation, update and rollback instructions,
  a troubleshooting guide and Telegram examples ready to copy.

[Compare with 1.1.14](https://github.com/alexalexandrow/odobot/compare/v1.1.14...v1.2.0)

## [1.1.14] - 2026-12-12

### Added

- Enabled private vulnerability reporting on GitHub and linked it from the
  README and issue chooser. The [security policy](https://github.com/alexalexandrow/odobot/blob/v1.1.14/SECURITY.md)
  covers supported versions, credential exposure and deployment settings.

[Compare with 1.1.13](https://github.com/alexalexandrow/odobot/compare/v1.1.13...v1.1.14)

## [1.1.13] - 2026-12-12

### Added

- CI lints tracked Markdown and checks local links, heading anchors, images,
  Compose tags and installation examples against the project version.
- External links are checked separately every Tuesday and on manual runs.

[Compare with 1.1.12](https://github.com/alexalexandrow/odobot/compare/v1.1.12...v1.1.13)

## [1.1.12] - 2026-12-12

### Changed

- Replaced inherited design drafts, completed task lists and tooling notes
  with a current [architecture guide](https://github.com/alexalexandrow/odobot/blob/v1.1.12/docs/architecture.md).
- Updated contributor commands to use the lockfile. Existing editor hooks,
  upstream credits and the MIT license remain in place.

[Compare with 1.1.11](https://github.com/alexalexandrow/odobot/compare/v1.1.11...v1.1.12)

## [1.1.11] - 2026-12-12

### Added

- A [HexOS guide](https://github.com/alexalexandrow/odobot/blob/v1.1.11/docs/installation/hexos.md)
  for connecting to an existing LubeLogger server, migrating external group
  rules, backing up SQLite and verifying an upgrade.

[Compare with 1.1.10](https://github.com/alexalexandrow/odobot/compare/v1.1.10...v1.1.11)

## [1.1.10] - 2026-12-12

### Added

- A [TrueNAS SCALE installation guide](https://github.com/alexalexandrow/odobot/blob/v1.1.10/docs/installation/truenas-scale.md)
  covering dataset permissions, deployment, verification, rollback and troubleshooting.

[Compare with 1.1.9.1](https://github.com/alexalexandrow/odobot/compare/v1.1.9.1...v1.1.10)

## [1.1.9.1] - 2026-12-12

### Fixed

- Dependabot skips HTTPX 0.29.0 because python-telegram-bot 22.8 requires
  HTTPX below 0.29. The failed update previously interrupted the uv job.
  Runtime dependencies are unchanged. Revisit this exception when updating
  python-telegram-bot.

[Compare with 1.1.9](https://github.com/alexalexandrow/odobot/compare/v1.1.9...v1.1.9.1)

## [1.1.9] - 2026-12-12

### Changed

- The TrueNAS Custom App template groups user settings and dataset instructions.
  The user allowlist now requires explicit configuration instead of a sample ID.
- CI checks the pinned image and storage settings. Before publishing, the AMD64
  Compose test recreates the container with a temporary host directory, checks
  SQLite persistence under UID/GID 10001 and exercises the polling health check.

[Compare with 1.1.8](https://github.com/alexalexandrow/odobot/compare/v1.1.8...v1.1.9)

## [1.1.8] - 2026-12-12

### Added

- GitHub Releases include Docker archives for Linux AMD64 and ARM64, both
  Compose templates and SHA256SUMS. Archives use the exact scanned manifests.
- The release job reloads each archive with Docker and verifies the architecture,
  image ID and source revision. It checks downloaded files before and after publication.

[Compare with 1.1.7](https://github.com/alexalexandrow/odobot/compare/v1.1.7...v1.1.8)

## [1.1.7] - 2026-12-12

### Added

- Version tags now publish GitHub Releases from the matching changelog entry
  after CI, Gitleaks, Trivy and the multi-platform Docker build succeed.
- Manual runs accept a release tag. Re-running a published tag skips image
  and release publication to preserve existing artifacts.

[Compare with 1.1.6.2](https://github.com/alexalexandrow/odobot/compare/v1.1.6.2...v1.1.7)

## [1.1.6.2] - 2026-12-12

### Changed

- Updated the pinned setup-uv action from 7.6.0 to 10.4.2 (#4).
  CI and Docker continue to use uv 0.13.12.
- Updated packaging from 26.2 to 26.4 for development and lockfile checks (#5).
  Runtime dependencies and deployment settings are unchanged.

[Compare with 1.1.6.1](https://github.com/alexalexandrow/odobot/compare/v1.1.6.1...v1.1.6.2)

## [1.1.6.1] - 2026-12-12

### Fixed

- Prevented the Telegram library downgrade proposed in #3 by requiring
  python-telegram-bot 22.8 or newer and keeping HTTPX on 0.28.x.
- CI compares locked registry versions with the base commit or previous release.

### Changed

- Updated pydantic-settings, pytest, pytest-asyncio, Hypothesis and Ruff.
- Updated actions/checkout and setup-uv from #1 and #2. Dependabot now groups
  development tools separately from runtime packages.
- This maintenance release uses a fourth version component before 1.1.7.

[Compare with 1.1.6](https://github.com/alexalexandrow/odobot/compare/v1.1.6...v1.1.6.1)

## [1.1.6] - 2026-12-12

### Added

- Trivy scans uv dependencies (including development packages) and supported
  configuration files on pull requests, pushes to main and releases. Daily
  scans also cover the published AMD64 and ARM64 images. Actions summaries
  show severity counts. High and critical findings block new release tags in GHCR.

[Compare with 1.1.5](https://github.com/alexalexandrow/odobot/compare/v1.1.5...v1.1.6)

## [1.1.5] - 2026-12-12

### Added

- Gitleaks scans full Git history on pull requests, pushes to main, weekly
  and before publishing Docker images. Findings block publication and secret
  values are redacted. A manual scan is available in GitHub Actions.

[Compare with 1.1.4](https://github.com/alexalexandrow/odobot/compare/v1.1.4...v1.1.5)

## [1.1.4] - 2026-12-12

### Added

- Configured weekly Dependabot checks for uv, GitHub Actions and Docker
  on Mondays at 06:00 Europe/Riga. Minor and patch updates are grouped by
  ecosystem. Major updates are reviewed separately. No automatic merging.

[Compare with 1.1.3](https://github.com/alexalexandrow/odobot/compare/v1.1.3...v1.1.4)

## [1.1.3] - 2026-12-11

### Added

- Enabled GitHub Issues with separate forms for bugs, feature requests and
  installation problems. Each form applies a label and asks users to remove sensitive data.

[Compare with 1.1.2](https://github.com/alexalexandrow/odobot/compare/v1.1.2...v1.1.3)

## [1.1.2] - 2026-12-11

### Changed

- Redesigned the README with a shorter Docker setup, a NAS installation path,
  command examples and links to releases, build checks and project credits.

[Compare with 1.1.1](https://github.com/alexalexandrow/odobot/compare/v1.1.1...v1.1.2)

## [1.1.1] - 2026-12-11

### Added

- A changelog with release history, versioning rules and links to compare changes.

[Compare with 1.1.0](https://github.com/alexalexandrow/odobot/compare/v1.1.0...v1.1.1)

## [1.1.0] - 2026-12-11

### Added

- Built-in group controls via `GROUP_MODE` and `ALLOWED_CHAT_IDS`. Remove the external
  guard mount and `PYTHONPATH=/custom` when upgrading from 1.0.
- A TrueNAS Custom App template and a Docker health check for Telegram polling.
- Trivy scans of both architectures before publishing image tags.

### Changed

- Dates use `Europe/Riga` by default. Override the time zone with `TZ`.
- Confirmed queue entries expire after 30 days. Set `SENT_RETENTION_DAYS=0`
  to retain them indefinitely.

### Fixed

- Fuel, service and odometer submissions check vehicle history after uncertain
  writes and before retries to reduce duplicates.
- The bot recognizes API rejections even on HTTP 200. Repeated API errors
  exhaust the retry budget, while network outages pause delivery.

[Compare with 1.0.0](https://github.com/alexalexandrow/odobot/compare/v1.0.0...v1.1.0)

## [1.0.0] - 2026-12-11

### Added

- First independent release, with CI, multi-platform Docker images on GHCR
  and an offline Linux AMD64 archive.

### Security

- Integrated [upstream PR #15](https://github.com/19eddie/lubelogger-telegram-bot/pull/15)
  for non-root containers and stricter callback authorization.
- Prevented Telegram credentials from appearing in HTTP request logs.

[Unreleased]: https://github.com/alexalexandrow/odobot/compare/v1.15.11...main
[1.15.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.11
[1.15.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.10
[1.15.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.9
[1.15.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.8
[1.15.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.7
[1.15.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.6
[1.15.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.5
[1.15.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.4
[1.15.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.3
[1.15.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.2
[1.15.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.1
[1.15.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.15.0
[1.14.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.14.4
[1.14.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.14.3
[1.14.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.14.2
[1.14.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.14.1
[1.13.15]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.15
[1.13.14]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.14
[1.13.13]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.13
[1.13.12]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.12
[1.13.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.11
[1.13.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.10
[1.13.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.9
[1.13.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.8
[1.13.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.7
[1.13.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.6
[1.13.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.5
[1.13.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.4
[1.13.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.3
[1.13.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.2
[1.13.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.1
[1.13.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.13.0
[1.12.12]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.12
[1.12.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.11
[1.12.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.10
[1.12.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.9
[1.12.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.8
[1.12.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.7
[1.12.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.6
[1.12.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.5
[1.12.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.4
[1.12.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.3
[1.12.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.2
[1.12.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.1
[1.12.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.12.0
[1.11.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.8
[1.11.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.7
[1.11.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.6
[1.11.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.5
[1.11.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.4
[1.11.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.3
[1.11.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.2
[1.11.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.1
[1.11.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.11.0
[1.10.22]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.22
[1.10.21]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.21
[1.10.20]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.20
[1.10.19]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.19
[1.10.18]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.18
[1.10.17]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.17
[1.10.16]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.16
[1.10.15]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.15
[1.10.14]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.14
[1.10.13]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.13
[1.10.12]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.12
[1.10.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.11
[1.10.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.10
[1.10.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.9
[1.10.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.8
[1.10.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.7
[1.10.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.6
[1.10.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.5
[1.10.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.4
[1.10.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.3
[1.10.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.2
[1.10.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.1
[1.10.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.10.0
[1.9.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.9.2
[1.9.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.9.1
[1.9.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.9.0
[1.8.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.8.2
[1.8.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.8.1
[1.8.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.8.0
[1.7.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.7.2
[1.7.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.7.1
[1.7.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.7.0
[1.6.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.10
[1.6.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.9
[1.6.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.8
[1.6.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.7
[1.6.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.6
[1.6.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.5
[1.6.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.4
[1.6.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.3
[1.6.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.2
[1.6.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.1
[1.6.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.6.0
[1.5.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.9
[1.5.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.8
[1.5.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.7
[1.5.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.6
[1.5.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.5
[1.5.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.4
[1.5.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.3
[1.5.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.2
[1.5.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.1
[1.5.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.5.0
[1.4.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.10
[1.4.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.9
[1.4.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.8
[1.4.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.7
[1.4.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.6
[1.4.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.5
[1.4.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.4
[1.4.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.3
[1.4.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.2
[1.4.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.1
[1.4.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.4.0
[1.3.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.7
[1.3.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.6
[1.3.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.5
[1.3.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.4
[1.3.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.3
[1.3.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.2
[1.3.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.1
[1.3.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.3.0
[1.2.18]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.18
[1.2.17]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.17
[1.2.16]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.16
[1.2.15]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.15
[1.2.14]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.14
[1.2.13]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.13
[1.2.12]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.12
[1.2.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.11
[1.2.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.10
[1.2.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.9
[1.2.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.8
[1.2.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.7
[1.2.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.6
[1.2.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.5
[1.2.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.4
[1.2.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.3
[1.2.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.2
[1.2.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.1
[1.2.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.2.0
[1.1.14]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.14
[1.1.13]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.13
[1.1.12]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.12
[1.1.11]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.11
[1.1.10]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.10
[1.1.9.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.9.1
[1.1.9]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.9
[1.1.8]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.8
[1.1.7]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.7
[1.1.6.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.6.2
[1.1.6.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.6.1
[1.1.6]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.6
[1.1.5]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.5
[1.1.4]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.4
[1.1.3]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.3
[1.1.2]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.2
[1.1.1]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.1
[1.1.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.1.0
[1.0.0]: https://github.com/alexalexandrow/odobot/releases/tag/v1.0.0
