# Install OdoBot on HexOS

Use HexOS Deck to open the server and TrueNAS to manage this custom Compose
app. The procedure assumes LubeLogger already works. Leave that server running
when you stop or replace the Telegram bot.

## Open the right server

1. In HexOS Deck, select the NAS hosting the bot. Note the address and port
   you use to open LubeLogger on the LAN.
2. Open **Settings → TrueNAS**. Sign in with the NAS administrator account.
   See the [HexOS application guide](https://docs.hexos.com/troubleshooting/apps.html)
   for the sign-in flow and application name restrictions.
3. In TrueNAS **Apps**, check for an existing bot. If one exists, follow
   [the upgrade procedure](#upgrade-an-existing-bot) instead of creating a second instance.

## First installation

1. In TrueNAS, [prepare a dedicated dataset](truenas-scale.md#prepare-persistent-storage).
   The bot needs its own writable directory for SQLite at `/data`.
   Keep the LubeLogger application files and the bot database separate.
2. Edit a private copy of [the Custom App template](../../docker-compose.truenas.yml).
   Use the LAN address of the existing LubeLogger server, including scheme and
   port, for example `http://192.168.1.100:8080`. Inside the bot, `localhost`
   refers to the bot container. A Compose service name only works on a shared
   network where the name resolves. Use HTTPS when available.
3. Enter the token, allowed user IDs, LubeLogger credentials and dataset
   path as described in [Deploy the bot](truenas-scale.md#deploy-the-bot).
   For a family group, use `GROUP_MODE: "mention_only"` and set
   `ALLOWED_CHAT_IDS` to the group's negative numeric ID. With an empty chat
   list, authorized users can issue commands in any group that includes the bot.
4. In TrueNAS **Apps → Discover Apps → ⋮ → Install via YAML**, choose a
   unique name such as `odobot` that does not conflict with a
   HexOS catalog app. Paste the YAML, save and wait for startup.
5. [Verify the installation](#verify-and-troubleshoot) before relying on it.

## Upgrade an existing bot

1. In a private chat, record the selected vehicle, language and counts from
   `/queue`. Check pending writes in LubeLogger. Save the original image
   tag and configuration privately, including the host path, `DB_PATH`,
   allowlists and custom settings.
2. Stop only the old bot. Snapshot the entire dataset and back it up separately.
   Preserve any external scripts with the old configuration for rollback.
3. Edit the existing TrueNAS app. Use the full image reference from the
   [desired release](https://github.com/alexalexandrow/odobot/releases)
   and keep the original dataset mounted at `/data`. Check write access for
   UID/GID 10001, including existing SQLite files.
4. **Moving from an external Group Guard:** copy its restrictions into
   `ALLOWED_USER_IDS` and `ALLOWED_CHAT_IDS` first. Remove the guard's
   `/custom` bind mount and `PYTHONPATH=/custom` override from the new YAML.
   Group filtering is built in from v1.1.0. Keep the writable `/tmp` tmpfs
   for Telegram health checks. If custom rules cannot be represented, set
   `GROUP_MODE: "disabled"` until you have reviewed them.
5. Start the updated app. Compare vehicle, language and queue state with
   step 1. Pending counts can decrease after delivery. Verify those records
   in LubeLogger before resubmitting anything. If necessary, follow
   [the rollback procedure](truenas-scale.md#upgrade-and-rollback).

For a Custom App managed through TrueNAS, follow the
[image update guide](truenas-scale.md#upgrade-and-rollback).
If the dialog shows `1.0.0` or `custom`, confirm the running OdoBot version
in a fresh private `/start` response.

## Verify and troubleshoot

- In private, send `/start`, select a vehicle, then check `/status`, `/last odo`
  and `/queue`. Restart the app in TrueNAS and confirm the selection persists.
- In an allowed group, send `/status@your_bot` with the actual bot username.
  Group replies are visible to other members. Use private chats for sensitive data.
- If deployment fails, inspect the task in TrueNAS and the app logs.
  Check for a name conflict, missing dataset, incorrect permissions or
  duplicate polling. See [common errors](truenas-scale.md#troubleshooting).
  Remove tokens, API keys, hostnames and IDs before sharing logs.
