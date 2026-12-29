# OdoBot · TrueNAS Community application draft

This directory stages the [application](ix-dev/community/odobot/README.md)
for local validation. Install using the [Custom App guide](../docs/installation/truenas-scale.md)
until the application is accepted. No catalog entry or media has been published.

The package version starts at 1.0.0 independently of the bot. Its image is
pinned to a published multi-platform digest. The [catalog revision](upstream-revision)
selects the upstream metadata tools and library. Catalog URLs, maintainer
fields and the icon path follow the upstream format for a future submission.
Refresh the digest, media and date before submitting the package.

See the [catalog media](media/README.md) for the icon and sample conversations.

## Package layout

| File | Purpose |
| --- | --- |
| [app.yaml](ix-dev/community/odobot/app.yaml) | Application version, library hash, identity and catalog metadata |
| [item.yaml](ix-dev/community/odobot/item.yaml) | Listing generated from the application metadata |
| [ix_values.yaml](ix-dev/community/odobot/ix_values.yaml) | Pinned bot v1.15.11 and permissions helper images |
| [questions.yaml](ix-dev/community/odobot/questions.yaml) | Settings form, private fields, authentication choices and storage |
| [Compose template](ix-dev/community/odobot/templates/docker-compose.yaml) | TrueNAS rendering rules for production and offline tests |

The draft pins the [OdoBot v1.15.11](https://github.com/alexalexandrow/odobot/releases/tag/v1.15.11)
image index for Linux AMD64 and ARM64. Verify the revision on both platforms
and replace this pin with the submission candidate before applying. The
release job substitutes the scanned candidate digest in a disposable copy
before assigning public tags. For a live installation use the version in the
[Custom App YAML](../docker-compose.truenas.yml).

## Settings and storage

The form defaults to API key authentication, explicitly addressed group
commands, UTC, one CPU and 512 MB of memory. Select the local time zone for
record dates. Choose Basic authentication for older servers or explicitly
disable authentication for a private server that accepts anonymous requests.
Only credentials for the selected mode reach the container.

The default identity is 568:568. A new ixVolume uses a short-lived root
helper to check and, if necessary, change the owner of the volume directory.
The helper has no network and runs without recursive ownership changes.
An existing host path skips the helper. Preserve the old identity (usually
10001:10001) and verify access to the directory and existing SQLite files.

## Reproduce the checks

From the repository root on Linux AMD64 with Docker and the Compose plugin,
run the following command. The first run downloads the validator and the
catalog library. The renderer runs offline without the Docker socket.

```bash
bash .github/scripts/check-catalog.sh
```

With rootless Podman and the Docker Compose CLI installed, prefix the command
with `ENGINE=podman`. Pass `--upstream` to check the latest upstream revision
without editing the pin. The [catalog workflow](../.github/workflows/catalog.yml)
also runs that comparison weekly.

The [probe](../.github/scripts/catalog_probe.py) validates metadata, the
library hash and the question schema. It renders four scenarios in both
production and CI modes, then rejects invalid credentials, IDs, storage,
identity and environment overrides. All fixtures contain synthetic values.

The [release workflow](../.github/workflows/release.yml) starts the AMD64
candidate with both rendered storage configurations in offline mode. It
requires a healthy diagnostic and a failing Telegram polling check, recreates
both containers and verifies the stored preferences and queue. A final
comparison checks the stopped clone against the original before and after
rollback. The production variants are validated without starting a poller.

Use the [acceptance worksheet](../docs/nas-acceptance.md) for new results.
See the [TrueNAS lab record](../docs/platform-regression.md) for middleware
installation, actual ixVolume provisioning and the remaining field checks.
See the [migration guide](../docs/installation/custom-app-migration.md)
for dataset cloning and rollback.
