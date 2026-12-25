# Container maintenance

## Runtime decision · 2026-12-19

Keep the minimal Alpine runtime. It passed the offline probes and the release
scan on Linux AMD64 and ARM64. A change to Wolfi would require supplying time
zone data, rebuilding Python dependencies for glibc and repeating the NAS
upgrade and rollback tests.

Trivy 0.77.0 scanned each platform separately on the same day. The alternatives
were stock Python images. Only the Alpine image included OdoBot. Counts are
package findings per architecture and depend on each distribution's advisories.

| Image | HIGH / CRITICAL on each platform | Offline result |
| --- | --- | --- |
| OdoBot 1.14.2, Alpine 3.25 | 0 / 0 | SQLite WAL, CA roots and Europe/Riga passed |
| Distroless Python, Debian 13 nonroot | 41 / 0 | Python 3.13.5, SQLite integrity check, CA roots and Europe/Riga passed |
| Chainguard Python, Wolfi | 0 / 0 | Python 3.15 loaded SQLite and TLS modules. Europe/Riga was missing |

Repeat with the following index references. For each image use
`trivy image --scanners vuln --platform linux/amd64 "$image"` and repeat with
`linux/arm64`. Run the interpreter with networking disabled and UID 10001.
Check `zoneinfo.ZoneInfo("Europe/Riga")`, `ssl.create_default_context().get_ca_certs()`
and SQLite's `PRAGMA integrity_check`.

- `ghcr.io/alexalexandrow/odobot@sha256:ea5a2ba8ea34ed5a3bb3d461fc61437ca023b64de1a469ccbec0f22eecb2e3da`
- `gcr.io/distroless/python3-debian13@sha256:ea9e345788506e3b546f48ac256f461ab4c98bd08360878ae27fb1ec500304f0`
- `cgr.dev/chainguard/python@sha256:1dca1874f8172e0dcd241189a0677e59295b9615983dd29eed68a012d33d3613`

## What ships

The [Dockerfile](../Dockerfile) builds from Python's Alpine image and installs
its shared library dependencies into an empty root with the CA bundle,
time zones and APK inventory. The final image starts from scratch. BusyBox,
its shell, ssl_client, apk, pip and uv stay out. Use an explicit Python command
such as `docker compose exec odobot python -m bot.health` for diagnostics.

As of v1.14.4 both platforms use Alpine 3.25 stable packages. The build
requires at least `sqlite-libs=3.54.1-r1` and stops if a mirror is behind.
ARM64 previously used 3.55.0-r0 from edge. Before upgrading, make a
[backup](backup-restore.md) and keep the previous image available for rollback.

[Runtime checks](../.github/scripts/runtime_probe.py) run offline with a
read-only root, no capabilities and disposable temporary storage. The checks
ensure that package metadata remains readable, verify UID and GID 10001,
check CA roots and Riga seasonal offsets, and reopen a committed SQLite
database in WAL mode. The database never touches the user's dataset.

## Verify a release

Starting with v1.14.2, Cosign signs the multi-platform GHCR index. Verify
the exact version and workflow identity before pulling by digest. This example
uses the v1.15.10 index and Cosign 3.1.5.

```bash
repo=alexalexandrow/odobot
tag=v1.15.10
digest=sha256:sha256:sha256:32c14d77dd3e6d812c7dd880ca8067b2faf8501f011ca7bbcc0a12d10b7a0ec1
cosign verify \
  --certificate-identity "https://github.com/$repo/.github/workflows/release.yml@refs/tags/$tag" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  "ghcr.io/$repo@$digest" && docker pull "ghcr.io/$repo@$digest"
```

The signature covers the index and its referenced platform digests.
GitHub downloads have a separate checksum list. In a fresh directory, download
all assets and verify them before loading a tarball or inspecting an inventory.

```bash
gh release download v1.15.10 -R alexalexandrow/odobot
sha256sum --strict -c SHA256SUMS
jq -r '.metadata.component.name, (.components[] | select(.name == "sqlite-libs") | .purl)' \
  odobot-v1.15.10-linux-*.cdx.json
```

Each CycloneDX file names the scanned platform digest. Trivy inventories
detected packages. Use the source archive and Dockerfile to check the
Python interpreter and other files copied outside a package manager.

## Daily rebuilds

The [Trivy workflow](../.github/workflows/trivy.yml) runs daily at 03:41 UTC.
Use **Run workflow** on main to repeat the full check. Pushes and pull requests
run the repository scan. Daily jobs scan `latest` and independently rebuild
main on native AMD64 and ARM64 runners, even if a published scan fails.
The summary compares the Python platform digest and Alpine package versions.
A new commit on main may also explain a difference.

A clean rebuild leaves the published alert visible until a fixed release
ships. Review the differences and publish a fresh version through the
[release workflow](../.github/workflows/release.yml). Daily jobs have read-only
repository permissions and discard their local images. They never update a NAS.
High and critical findings block release promotion.

The first v1.14.0 build failed before registry publication. Its Git tag is
retained for traceability. The first installable release in this series is v1.14.1.
