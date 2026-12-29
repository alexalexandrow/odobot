# TrueNAS Community catalog integration review

See the [current audit](release-readiness.md) and [NAS acceptance worksheet](nas-acceptance.md) for pending live checks.

**Release plan.** Keep the [Custom App](installation/truenas-scale.md)
available. SQLite compatibility work began in v1.2.0. Submit the ready v2.0.0 build for review and target v2.0.1 for
the first Community catalog listing. See the [roadmap](../ROADMAP.md).

This review compares the original v1.1.7 proposal with bot v1.1.14 and
[truenas/apps at ca83c6a](https://github.com/truenas/apps/tree/ca83c6a5a95b0825d1431d02cde121bfaedeb645).
No catalog entry, external issue or pull request has been submitted.

## Release checks through v1.2.18

The [staged package](../catalog/README.md) includes metadata, a settings form,
the Compose template and synthetic test values. The package and a temporary
host path installation passed the [v1.2.15 release checks](https://github.com/alexalexandrow/odobot/actions/runs/49015418447).
The review below retains the original prototype findings for context.

The [AMD64 release check](../.github/scripts/test-truenas.sh) exercises
568:568 and 10001:10001 on both a bind mount and a fresh Docker volume.
Each combination runs offline diagnostics, writes and reads a preference
across containers, checks the file owner and rejects a read-only mount.
Only the disposable volume setup runs with ownership privileges. The bot
runs without capabilities. Polling is mocked and the diagnostic heartbeat
cannot satisfy the production health command.

The [v1.2.18 release checks](https://github.com/alexalexandrow/odobot/actions/runs/49021049207)
also cover recreation and rollback on populated datasets.
In the [TrueNAS lab](platform-regression.md), middleware provisioned an
ixVolume for a fresh installation and mounted a stopped ZFS clone during
migration. The permissions helper ran for the ixVolume. NFSv4 ACL inheritance,
the graphical flow and live Telegram delivery still need field verification. See the [installation guide](installation/truenas-scale.md)
for existing datasets and [offline diagnostics](configuration.md#offline-diagnostics)
for the CI commands.

## Findings from the prototype

| Original proposal | Review and evidence |
| --- | --- |
| Add a companion under `ix-dev/community/odobot/` | Agree. [LubeLogger](https://github.com/truenas/apps/tree/master/ix-dev/community/lubelogger) already exists. The bot needs outbound access, its own dataset and no web portal, host networking, host API or published ports. |
| Build a dedicated CI command that refreshes the normal poll marker | Change. Simulated polling would make the operational health signal misleading. Use a separate diagnostic check only in the CI render. |
| Assume UID 568 will work | Confirmed for a fresh writable volume in the AMD64 test below. Existing host paths need a separate permission check. |
| Rely on additive columns for rollback | Insufficient. An old preferences writer reset an unknown column during a local rollback test. |
| Require three-component published tags | Enforced since v1.2.8. The changelog reader retains the three historical four-part versions. |
| Mirror a full catalog checkout and block releases against upstream HEAD | Use a reviewed, pinned catalog revision for reproducible checks. Test current upstream separately to detect drift. |
| Prepare assets and request inclusion after development | Discuss fit first. The existing PNG is 1254 × 1254. Supply a resized copy if requested and use synthetic data for screenshots. |

### What was tested

- Rendered the proposed Jinja template with its sample YAML values and TrueNAS
  library 2.3.23 using both values of `ci`. Both outputs passed
  `docker compose config --quiet`. The CI render selected `bot.selfcheck`,
  which was absent from v1.1.14 and shipped in v1.2.4. The normal render selected `bot.main`.
  This exercise did not validate metadata, the questions schema or a live deployment.
- Ran the published v1.1.14 Linux AMD64 image twice in rootless Podman with
  networking disabled, UID/GID 568, a read-only root, no capabilities, writable
  temporary storage and an isolated volume owned by that identity. Adapted the
  [NAS probe](../.github/scripts/nas_probe.py) to expect 568. The second container
  read the first container's vehicle choice. Missing, fresh and stale poll checks
  behaved correctly with mocked Telegram responses.
- Added a temporary preference column with a default to a disposable database,
  stored a custom value, then called the existing `set_active_vehicle`. The
  custom value reverted to the default. No production data was used.

## Recommended sequence

### 1. Confirm the submission route

Check for an existing request during preparation. Once v2.0.0 is ready, open an
[App Request](https://github.com/truenas/apps/blob/master/.github/ISSUE_TEMPLATE/app-request.yaml)
before submitting the catalog PR. Explain the independently maintained
fork, link to GHCR and the installation guide, and ask whether a network-free
CI command is acceptable. The [contribution rules](https://github.com/truenas/apps/blob/master/CONTRIBUTIONS.md)
leave acceptance to the maintainers. If declined, keep shipping Custom App YAML.

### 2. Protect the database before adding settings

Through v1.2.0, preference updates used `INSERT OR REPLACE`. Since v1.2.1,
[ConfigStore](../bot/services/config_store.py) updates only the selected field
and its timestamp using `ON CONFLICT(user_id) DO UPDATE`. Older images still contain the original
writers. Store new preferences in a separate table keyed by user ID so that
an old writer cannot reset future columns. Avoid cascading deletes from the
replaceable row. Test an actual old image writing to the upgraded database.

Track schema revisions with `PRAGMA user_version`. Recognize the unversioned
1.1 schema, migrate transactionally and reject unknown newer revisions before
writing. Test a fresh database, repeated startup, an interrupted upgrade,
and upgrade → old writer → upgrade with pending and failed queue entries.
Take a complete stopped-dataset backup before a live migration.

### 3. Separate runtime and CI health

The [catalog test runner](https://github.com/truenas/apps/blob/master/.github/scripts/ci.py)
uses Compose with a 600-second wait limit. Its fallback also recognizes some
clean exits. Avoid depending on the timeout or on exit handling.
[Cloudflared](https://github.com/truenas/apps/blob/master/ix-dev/community/cloudflared/templates/docker-compose.yaml)
shows a command override for CI. Its application-specific test cannot prove
that this bot can write SQLite.

- **Normal render.** Keep `python -m bot.main`, `BOT_HEALTHCHECK=1` and
  [bot.health](../bot/health.py). Only a successful Telegram poll refreshes
  the production marker. LubeLogger connectivity remains visible in `/status`.
- **CI render only.** Propose `python -m bot.selfcheck` with a distinct health
  command. Parse the real configuration with dummy credentials, create a
  uniquely named scratch database on the mounted filesystem, run schema
  initialization and verify a write/read transaction. Repeat a lightweight
  check periodically, report freshness separately under `/tmp` and clean up
  on termination. Never open the user's database or contact Telegram.
- Select that command only from the catalog's test values. Do not expose a
  diagnostic toggle in the user form. Require failure tests for a read-only
  dataset, missing configuration and a stale diagnostic marker. Verify the
  production render cannot pass health on the diagnostic marker.

### 4. Build the smallest useful form

Use `ix_volume` for fresh installations and allow an existing host path.
Keep `/data/bot.db` and the writable `/tmp` mount explicit. Default to
568:568 for new datasets and support 10001:10001 for migration.
The [permissions helper](https://github.com/truenas/apps/blob/ea58925909e6a2002c47a851106aeec441365568/library/2.3.25/deps_perms.py)
can change ownership in check mode. It can also skip host paths when ACLs
are enabled or automatic permissions are off. Do not assume it repairs
existing SQLite files or recursively change a shared dataset.

Require a private bot token, positive user IDs and an HTTP(S) server URL.
Validate IDs with the same rules as [BotConfig](../bot/config.py), including
rejection of zero and positive group IDs. Require the selected credentials
and omit inactive credentials when switching auth modes. A complete Basic
Auth pair overrides an API key in the current client. Make group access
explicit, explain an empty group allowlist and use the NAS time zone.
Leave display units and retry tuning in additional environment settings.
Reject overrides of storage, health, credentials and authorization settings.

Test API key with a fresh volume, Basic Auth with an existing dataset and
explicitly unauthenticated access on a private test server. Check both rendered
commands, health tests, users, permissions and absence of published ports.
Generate metadata and library hashes using the current catalog tools.
Use a real published image digest for the submission.

### 5. Make image publication recoverable

[Renovate](https://github.com/truenas/apps/blob/master/.github/renovate-config.js)
reads registry tags from image entries in `ix_values.yaml`. The catalog
package version and bot version advance independently. A new GitHub release
alone cannot deliver new questions or migrate saved values. Changes to forms
need a catalog PR. The [catalog publishing workflow](https://github.com/truenas/apps/blob/master/.github/workflows/update_catalog.yaml)
runs after validation. Users still need to apply an available update.

The [release workflow](../.github/workflows/release.yml) now checks the
version index, platform digests and revision before reusing published images.
It serializes publication, preserves newer aliases and skips public releases.
See [release recovery](release-recovery.md) for retry procedures. The
[upgrade tests](architecture.md#rollback-boundary) cover both v1.1.14 and
the preceding release.

The release workflow verifies the AMD64 digest in a separate job without
publishing credentials before assigning public tags. The [catalog workflow](../.github/workflows/catalog.yml)
also checks upstream compatibility weekly. After acceptance, use
the upstream definition as the source of truth and retain only test fixtures
and the revision reference here.

### 6. Verify on a test NAS before submission

Deploy both storage modes, confirm a successful private Telegram exchange,
recreate the container and verify preferences and queue counts. For migration,
stop the old poller first, back up the entire dataset and retain the original
identity where possible. Test rollback on a copy and reconcile pending writes
before reconnecting. Never run two pollers with the same token.

Submit using the [app addition checklist](https://github.com/truenas/apps/blob/master/.github/PULL_REQUEST_TEMPLATE/app_addition.md),
including AI disclosure, test results and icon. After review, pin the v2.0.1
image digest in the proposed entry and rerun the suite. Confirm discovery and installation
on a test NAS before advertising catalog support. Track HexOS availability
separately. The existing [HexOS instructions](installation/hexos.md) use the
TrueNAS Custom App path.
