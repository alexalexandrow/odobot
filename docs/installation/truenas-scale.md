# Install OdoBot on TrueNAS SCALE

This guide uses the Docker Compose **Install via YAML** option. If your Apps
screen lacks it, check [TrueNAS Custom Apps](https://apps.truenas.com/managing-apps/installing-custom-apps/)
before proceeding. The bot uses an existing LubeLogger server.

## Before installing

- Configure an Apps pool. The NAS needs access to GHCR to pull the image,
  unless you [import an offline archive](../../README.md#truenas-scale--hexos).
  The running bot needs outbound access to Telegram and your LubeLogger server.
  It requires no incoming port or public URL.
- Get a bot token from [BotFather](https://t.me/BotFather), numeric Telegram
  user IDs, the LubeLogger base URL and an Editor API key if authentication
  is enabled. Use a URL reachable from inside the container.
- Download `docker-compose.truenas.yml` from the [release](https://github.com/alexalexandrow/odobot/releases/latest).
  Keep a private copy. The published [template](../../docker-compose.truenas.yml)
  contains placeholders. Never post the completed file or credentials.

## Prepare persistent storage

1. Under **Datasets**, choose an existing parent on the data pool and select
   **Add Dataset**. Create a dedicated child named `odobot`.
   For example, a child of `tank/apps` uses the host path
   `/mnt/tank/apps/odobot`. For an upgrade, reuse the existing
   bot dataset. Keep it separate from the LubeLogger server database.
2. Select the child and edit **Permissions**. The image runs as UID and GID
   `10001`. Grant that identity read, write and directory traversal on the child.
   With an NFSv4 ACL, use **Modify** with inheritance for files and directories.
   With POSIX permissions, grant the corresponding owner or group access.
   Check the identity mapping before granting access and allow traversal of
   parent directories. Leave unrelated datasets and ACLs untouched.
3. For an existing installation, ensure that `bot.db`, `bot.db-wal` and
   `bot.db-shm`, when present, are writable. SQLite must also be able to
   create and remove files in the directory. See [TrueNAS ACL configuration](https://www.truenas.com/docs/scale/datasets/permissions/configuringacls/).

### Choosing the container identity

The Custom App template defaults to `user: "10001:10001"`. For a dedicated
dataset provisioned for the TrueNAS apps identity, you can instead set
`user: "568:568"` and grant that identity the permissions above. Both pairs
are tested with a read-only container root and writable `/tmp` and `/data`.
Mount the dataset explicitly. The image directory alone belongs to 10001.

Keep the current identity on upgrades. To change it, stop the bot, back up
the dataset and verify directory and SQLite file access for the new identity
before switching. The bot never changes ownership or repairs ACLs.

## Deploy the bot

1. Set the following values in the private YAML copy. Keep strings quoted.
   Use `$$` for a literal dollar sign in a Compose value.

   | Setting | Value |
   | --- | --- |
   | `TELEGRAM_BOT_TOKEN` | Token from BotFather |
   | `ALLOWED_USER_IDS` | Your numeric user IDs, separated by commas |
   | `LUBELOGGER_URL` | Server origin with scheme and port, without an API suffix |
   | `LUBELOGGER_API_KEY` | Editor key, or an empty string if authentication is disabled |
   | `volumes[].source` | Full existing dataset path on this NAS |

2. Keep the mount target at `/data` and the writable `/tmp` tmpfs. Set
   `GROUP_MODE` to `disabled` for private use. Otherwise review the
   [group allowlist](../commands.md#groups) before adding the bot to a group.

3. Stop any previous instance using this token. In **Apps → Discover Apps**,
   open **⋮ → Install via YAML**. Name the app `odobot`,
   paste the edited Compose file and save. Wait for the container to start.

## Verify the installation

In a private Telegram chat, send `/start`, select a vehicle and run `/status`
and `/queue`. Check the LubeLogger connection separately from Docker health,
which measures Telegram polling. Restart the app once. Run `/last odo` and
verify the same vehicle is still selected, even if it has no readings.

## Upgrade and rollback

For pre-OdoBot apps, keep the old app and dataset names. Follow the
[rename instructions](../../README.md#updating-the-bot) before upgrading.

### Choose an update policy

Check `image:` under **Apps → Installed → OdoBot → Edit**. The release
template pins a version. Keep your private YAML and change only this field
when switching policies.

| Image | What happens when a new release ships |
| --- | --- |
| `ghcr.io/alexalexandrow/odobot:v1.15.10` | Stays on this release. Edit the tag to change versions. |
| `ghcr.io/alexalexandrow/odobot:v1` | Tracks stable 1.x releases. Use this to stay on v1 when v2 ships. |
| `ghcr.io/alexalexandrow/odobot:latest` | Tracks the newest stable release, including a future major version. |

TrueNAS [monitors upstream images](https://apps.truenas.com/managing-apps/managing-installed-apps/).
An alert does not mean the new container has started. The TrueNAS
[Custom App defaults](https://github.com/truenas/apps_validation/blob/master/catalog_reader/custom_app.py)
use `1.0.0` and `custom`. A dialog showing `1.0.0 → 1.0.0` can still refer to
a changed image. Check OdoBot's version in a **fresh** private `/start`
response or reopen the main menu (available from v1.15.9).

### Update a running installation

1. Record the current OdoBot version, vehicle, language and `/queue` state.
   Save the YAML privately. With a moving tag, also record the exact release
   tag for rollback. Review the [changelog](../../CHANGELOG.md).
2. Stop the app, snapshot the complete bot dataset and keep a separate
   [backup](../backup-restore.md). Keep your existing host path, mount at
   `/data`, identity, secrets and allowlists. When leaving v1.0, follow the
   [group guard migration](../../README.md#truenas-scale--hexos).
3. For `v1` or `latest`, select **OdoBot** in **Apps → Installed** and use
   **Application Info → ⋮ → Update** if offered. Confirm only this app.
   TrueNAS can pull the image and redeploy it under the same tag.
   For a fixed tag, use **Edit**, change `image:` to the desired full
   reference and save. Start the app if it remains stopped.
4. If the dialog shows only `--` and **Update** stays disabled, cancel it.
   Use **Edit** on the existing app to pin an explicit release from the table.
   This changes the update policy until you switch back. Avoid creating a
   second bot with the same Telegram token.
5. Check the version in Telegram, then run `/status`, `/last odo` and
   `/queue`. Check the selected vehicle and language. Pending records may
   have been delivered during the restart. Check LubeLogger before retrying.

### Roll back a moving tag

Stop OdoBot. Edit the existing YAML to use the previous **exact** release,
using the tag recorded in step 1 (for example, `v1.15.9`). Restoring a YAML file
with `latest` or `v1` can pull the same new image again. Keep the existing
mount and start the app. Repeat the checks above.

If database recovery is necessary, preserve the current data first.
Restore the stopped backup to a separate dataset and point the old version
at that copy. Reconcile the queue with LubeLogger before replaying entries.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Missing bind source | Create the directory and match its exact host path. Compose will not create it. |
| SQLite is read-only | Check the configured UID/GID, directory access and existing database files. |
| Bot silent or polling conflict | Confirm the token, user allowlist and that only one instance is running. |
| Healthy container but no records | Check the URL, DNS, TLS trust and API permissions with `/status`. |
| Empty preferences after upgrade | Stop before adding records and check the old dataset path and `DB_PATH`. |

## Future catalog migration

Use the [Custom App migration guide](custom-app-migration.md) to rehearse
a stopped-dataset clone, compare records offline and plan rollback.
