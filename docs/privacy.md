# Where OdoBot data goes

OdoBot runs on the operator's host. Messages still travel through Telegram.
Before sharing a bot, decide who may see the vehicles and who manages the
server, logs and backups.

## Data flow

| Location | Data and purpose | Who controls it |
| --- | --- | --- |
| Telegram | Commands, chat and sender IDs, language code, button responses, bot replies, notifications and exported files | Telegram and the participants in the destination chat |
| OdoBot process | Incoming updates, active prompts, API results and report generation in memory | Host operator |
| SQLite on the host | Telegram user IDs, selected vehicles, preferences, draft fields, queued payloads, delivery state and subscriptions | Operator and anyone with access to the dataset or its copies |
| LubeLogger | Vehicle and history queries, reminder reads and submitted fuel, service and mileage records | LubeLogger administrator and accounts with access |
| Deployment settings | Telegram token, server URL, credentials and access lists | Operators with access to the environment, Compose files or NAS configuration |

A private report is generated in memory and sent through Telegram.
Private reports, PDFs, vehicle cards, history, selectors and notifications
can include the registration plate from the vehicle profile. Group selectors
omit the plate field. Check vehicle names and redact screenshots before sharing.

A downloaded CSV, PDF or settings restore command can outlive the bot.
Avoid putting personal information in service descriptions. Group replies
are visible to other members even when only one member can issue commands.

## Retention and removal

- [Sent queue rows](../bot/services/queue_service.py) expire after 30 days
  by default. `SENT_RETENTION_DAYS=0` disables cleanup. Pending and failed
  entries remain available for reconciliation.
- Use `/cancel` for an active draft and `/reminders off` on each subscribed
  vehicle to remove its subscription and delivery history.
- Resetting personal settings preserves language and active vehicle.
  Removing a user from the allowlist limits future access. Existing data
  remains in storage. There is no single command to erase every copy.
- Coordinate deletion separately for Telegram, LubeLogger, local storage,
  logs, exported files and [backups](backup-restore.md). Avoid deleting
  a shared volume to remove a single user's information.

## Operator checklist

Use `GROUP_MODE=disabled` for private deployments. For shared use, configure
[group and vehicle access](configuration.md#family-and-vehicle-access).
Limit access to the data directory, environment and logs. Review logs and
screenshots before sharing. Send suspected security issues through
[private reporting](../SECURITY.md).
