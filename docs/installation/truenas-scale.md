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

1. Save the current YAML privately and record the pinned image tag. Stop the
   app, snapshot the complete bot dataset and keep a separate backup.
2. Review the [changelog](../../CHANGELOG.md). Edit the existing app, change
   the full image reference to the desired release and retain the dataset, credentials
   and allowlists. When leaving v1.0, follow the
   [group guard migration](../../README.md#truenas-scale--hexos).
3. Start the app and repeat the verification above. From v1.15.9, send
   `/start` privately and check the version at the bottom of the main menu.
   Reopen the menu to refresh a message sent before the upgrade. If it fails, stop it,
   restore the previous YAML and image tag, and restart. If a database restore
   is needed, preserve the current data first and restore the backup to a
   separate dataset. Point the previous YAML at that copy. Reconcile pending
   entries with LubeLogger before replaying an older queue.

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
