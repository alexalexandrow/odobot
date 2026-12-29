# Pre-submission checks

## PDF reports and TrueNAS catalog validation · 1.15.11

On 2026-12-29 the [release workflow](https://github.com/alexalexandrow/odobot/actions/runs/52548982895)
verified the signed image index and all seven public asset checksums.
The GHCR tags `v1.15.11`, `v1` and `latest` resolved to the
[same index](container-maintenance.md#verify-a-release) at publication.
Offline runs on AMD64 and emulated ARM64 reported OdoBot v1.15.11 and
ReportLab 5.2.0. Two synthetic PDFs per language covered all eight
languages. Text extraction confirmed the test vehicle, plate, currency,
translated fuel label and percentages in financial reports.

The [catalog draft](../catalog/README.md) passed validation against
[TrueNAS Apps Library 2.3.25](https://github.com/truenas/apps/tree/ea58925909e6a2002c47a851106aeec441365568/library/2.3.25).
Eight Compose configurations passed and 21 invalid inputs were rejected.
The release workflow tested the candidate image on disposable storage.
After publication, the draft was updated to pin the v1.15.11 image index
for local rendering. A live installation on TrueNAS and catalog submission
remain pending.

Both Dependabot updates were merged. No open PRs remained after release.
The [Pillow alert](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9)
remained open at moderate severity. PyPI still listed 13.0.0 as the latest
release. Retest both PDF commands when a fix is available.

## TrueNAS Custom App updates · 1.15.10

On 2026-12-25 the [release run](https://github.com/alexalexandrow/odobot/actions/runs/51843675612)
passed. The [update probe](../.github/scripts/test-image-update.sh) moved a
local tag from 1.15.9 to 1.15.10, ran the previous pinned image, then started
1.15.10 again. Both the local Podman rehearsal and the AMD64 Docker release
job used isolated storage and synthetic data. SQLite integrity, active
vehicle, language, queued records, retries and saved preferences were checked.
A live TrueNAS UI update and real dataset permissions still require NAS testing.

Both published platforms reported v1.15.10 offline. Cosign verification
passed, `v1` and `latest` matched the signed release index, and all seven
asset checksums matched. No open PRs were found. Dependabot still reported
the moderate Pillow alert described below. PyPI offered 13.0.0 at review time.

## Installed version · 1.15.9

On 2026-12-25 the [release workflow](https://github.com/alexalexandrow/odobot/actions/runs/51834593582)
passed. Both published images returned `v1.15.9` from their local release
metadata without network access. The signed index matched `latest` and `v1`.
All seven checksums matched for each release from 1.15.1 through 1.15.9.

After 1.15.8 there were no open PRs. The Pillow advisory below remained
open. Version 13.1.0 is listed as patched, while PyPI still served 13.0.0.
Live NAS verification remains pending.

## Financial reports · 1.15.0

On 2026-12-25 the [release workflow](https://github.com/alexalexandrow/odobot/actions/runs/51817053927)
passed. Independent checks verified the signed index, both aliases and all
seven asset checksums. The financial reports were exercised with synthetic
data. Check a known vehicle against the installed LubeLogger API before
relying on category coverage or mileage estimates.

The post-release review found no open PRs and one moderate Dependabot alert.
ReportLab depends on Pillow 13.0.0. [GHSA-rr9w-vmjp-9cg9](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9)
affects ImageMath. No direct ImageMath calls were found in OdoBot or the
installed ReportLab sources. No patched version was available at review time.
Keep the alert open and retest both PDF commands on the next patched release.

## Container verification · 1.14.4

On 2026-12-21 the [release run](https://github.com/alexalexandrow/odobot/actions/runs/50847827852)
passed. The signed index matched both aliases, all seven download checksums
matched and both inventories listed stable SQLite 3.54.1-r1. See the
[verification commands](container-maintenance.md#verify-a-release).

## Container verification · 1.14.3

On 2026-12-19 the [release run](https://github.com/alexalexandrow/odobot/actions/runs/50477988588)
and [daily rebuild rehearsal](https://github.com/alexalexandrow/odobot/actions/runs/50478676849)
passed for both platforms. Independent verification covered the signed index,
both image archives, source archive, two Compose files and two CycloneDX
inventories. See [verification commands](container-maintenance.md#verify-a-release).
Live NAS acceptance and the catalog submission remain pending.

## Documentation audit · 1.13.14

The [published release](https://github.com/alexalexandrow/odobot/releases/tag/v1.13.14)
and its [workflow](https://github.com/alexalexandrow/odobot/actions/runs/49697988176)
passed the release gates. Both Linux image archives, the source archive
and the two Compose files matched the public checksums.

On 2026-12-16 the release preparation checks covered the following areas.

| Area | Evidence | Remaining work |
| --- | --- | --- |
| User guidance | The [index](README.md) covers every tracked guide. CI compares the command list, eight languages and environment table with the application. | Recheck after changes to entry points or settings. |
| Restore | A stopped synthetic SQLite profile survived archive, checksum, extraction and fingerprint comparison. Both legacy writer round trips passed. | Test the actual NAS identity and inherited ACLs on a disposable clone. |
| Catalog | At the time of this audit, the [draft](../catalog/README.md) pinned the 1.13.11 image index. The pinned and upstream runs used [revision 3ffc586](https://github.com/truenas/apps/tree/3ffc586bfd73609277b4b63fa2ebf369ce41cb5b) and library 2.3.23. Each validated eight Compose files and rejected 21 invalid inputs. | Refresh the index for 2.0.0, then repeat validation and [live acceptance](nas-acceptance.md). |
| Distribution | [Release checks](testing.md#release-evidence) cover the bot. Image archives and checksums are verified in the tag workflow. | Record the submission build and its publication links. |

**Submission is pending.** The current public deployment path is
[Custom App](installation/truenas-scale.md). Keep the App Request and
catalog PR separate from the bot release. Track them in the [roadmap](../ROADMAP.md#v20x--truenas-community-catalog).

## Verification baseline

On 2026-12-16, [1.13.0](https://github.com/alexalexandrow/odobot/tree/v1.13.0)
passed the [local coverage gate](testing.md#release-evidence). A new
pip-audit run against the locked runtime export reported no known
vulnerabilities. It excluded development tools and operating system packages.

The [1.12.12 publication](https://github.com/alexalexandrow/odobot/actions/runs/49389640873)
passed Gitleaks and Trivy. For each candidate, review its own workflow
and each platform summary. The [scan script](../.github/scripts/scan.sh)
blocks high and critical findings. A passing gate can include lower
severities. Record the tag, commit, image digest and date alongside results.
Track live NAS work separately in the [platform record](platform-regression.md).

## Historical security and performance measurements

On 2026-12-13 the [v1.9.0 workflow](https://github.com/alexalexandrow/odobot/actions/runs/49108457719)
passed Python 3.11 and 3.15 tests, Gitleaks and Trivy gates. Trivy blocks
high and critical findings. A separate local pip-audit check of the locked
runtime packages reported no known vulnerabilities. These checks cover
known advisories and configured rules at the time of the run.

For a repeat check from the repository root, use a temporary requirements
file and keep production settings out of the test environment.

```bash
runtime=$(mktemp)
uv export --locked --no-dev --no-emit-project --no-hashes -o "$runtime"
uvx pip-audit -r "$runtime" --no-deps --disable-pip
rm -f "$runtime"
uv run --locked pytest --cov=bot
uv run --locked python -m scripts.benchmark_subscriptions
```

For 1.9.0, local coverage was 90% across the bot with 503 tests. Review focused on
private routing, per-user vehicle rules, stale subscriptions and separation
of server state. Polling checks access before sharing raw reminders for a
vehicle within a cycle. Message text, preferences and delivery state remain
per user. The poll test covers two authorized users, a disallowed vehicle
and a removed user. Recheck these boundaries when changing subscriptions.

The median of 31 local updates to the last of 5,000 synthetic subscriptions
fell from 7.79 ms to 0.56 ms after using the compound primary key. This
measures configuration updates only. Every cycle still enumerates active
subscriptions, and API latency and NAS storage speed can dominate delivery.

## Database compatibility

Run `uv sync --locked` and `bash .github/scripts/check-legacy.sh` in a
trusted checkout containing the v1.0.0 and v1.1.14 tags. The test extracts
old Python code into separate temporary directories and uses the current
interpreter and dependencies. Both round trips passed locally. In v1.0.0
the fixture marks the last retry failed explicitly, matching the old writer.

The [v1.9.1 container run](https://github.com/alexalexandrow/odobot/actions/runs/49109354192)
also passed with the pinned v1.1.14 AMD64 image and previous v1.9.0 image.
Each wrote its original database, upgraded, wrote again after rollback and
returned to the candidate. Assertions include SQLite integrity, schema
revision, payloads, retry counts, sent, pending and failed states, vehicle,
language, timezone, energy unit, draft, quiet hours and delivery targets.
The Custom App clone rollback passed separately.

Use a stopped, backed-up dataset and test on a clone before a live upgrade.
Do not start two pollers with the same token. See the
[migration procedure](installation/custom-app-migration.md).

## Catalog evidence for v1.9.2

The [release](https://github.com/alexalexandrow/odobot/releases/tag/v1.9.2)
and [release run](https://github.com/alexalexandrow/odobot/actions/runs/49110321861)
identify the tested commit, checksums and offline downloads. Both published
platform manifests matched the architecture and revision checks. The AMD64
digest in the catalog job matched the published AMD64 manifest.

| Evidence | Result on 2026-12-13 |
| --- | --- |
| [TrueNAS apps revision](https://github.com/truenas/apps/tree/ca83c6a5a95b0825d1431d02cde121bfaedeb645) | Upstream HEAD matched the pin. Library 2.3.23 and its hash passed. |
| Local upstream check and pinned CI | API key, Basic, anonymous and host path each passed production and offline rendering. All 21 invalid cases failed as expected. |
| AMD64 offline candidate | Recreated both storage configurations and passed clone rollback. No Telegram polling. |
| Release files | Verified SHA256SUMS, both Compose files and the AMD64 and ARM64 archive metadata. |

Reproduce the upstream check with `ENGINE=podman bash .github/scripts/check-catalog.sh --upstream`.
See [catalog validation](../catalog/README.md) for prerequisites. The pinned
package keeps its historical baseline. The [prior NAS lab](platform-regression.md)
used v1.2.16 and v1.2.17. It does not establish a live v1.9.2 installation.

## Before submitting v2.0.0

Complete the [NAS acceptance worksheet](nas-acceptance.md) for the exact release candidate.

- [ ] Refresh the package image, digest, listing date and [media](../catalog/media/README.md).
- [ ] Rerun release and upstream checks. Record the new commit, workflow URLs,
  manifest digests, validator revision and release checksums.
- [ ] On a test NAS record SCALE version, identities and storage type. Test
  fresh ixVolume setup, a stopped Custom App clone, persistence and rollback.
- [ ] Use a dedicated test bot for a private exchange. Confirm authorized
  access and rejection of an unlisted test user. Remove identifying data
  from evidence and keep real credentials out of screenshots.
- [ ] Check duplicate requests, then follow the [submission sequence](../ROADMAP.md#v200--ready-for-integration-and-submission).
  Record the App Request and review links when available.

## Independent release verification

A release starts from the OdoBot tag. It needs no checkout, credentials
or image from the original author. It still uses GitHub, GHCR, the
Python and Alpine registries, uv, PyPI, the TrueNAS validator and
[historical images](release-recovery.md#historical-references) owned by
this project. A running installation needs Telegram and LubeLogger.

1. Check out the tag, run the [contribution checks](../CONTRIBUTING.md)
   and validate the installation template with
   `bash .github/scripts/check-truenas.sh`.
2. Run `bash .github/scripts/check-legacy.sh` with historical tags available.
   Compare the pinned catalog with `bash .github/scripts/check-catalog.sh --upstream`
   on a disposable runner. This checks templates only.
3. Review both scanned manifests and the offline candidate tests. The
   [archive job](../.github/scripts/archive-images.sh) reloads each image,
   checks its architecture, revision and license, then compares the app,
   notices and dependency metadata to the source tarball without starting
   either container.
4. Download the source, image archives, both YAML files and SHA256SUMS
   as an anonymous user. Run `sha256sum --strict -c SHA256SUMS`. Check
   that the source commit matches the tag and both OCI revisions.
   Confirm that the stable aliases point at the release index.
5. Keep live Telegram, HexOS and TrueNAS installation checks separate.
   See the [platform test record](platform-regression.md) for what has
   been exercised on an actual appliance.

### 1.11.8 verification record

On 2026-12-13 the release passed both architecture comparisons. Public
downloads of both images, both Compose files and the source archive matched
SHA256SUMS. A clean local build from the tag imported the application
offline with a read-only root filesystem. With Podman, use
`podman build --format docker -t odobot:local .` to preserve the Docker
health check. The default OCI build omitted that instruction in this test.

The local suite passed 602 tests with 3,236 measured statements and 830
branch outcomes covered. The TrueNAS library 2.3.23 at revision
`ca83c6a5a95b0825d1431d02cde121bfaedeb645` rendered eight valid Compose
variants and rejected 21 invalid inputs. Live Telegram and NAS installations
were outside this run.
