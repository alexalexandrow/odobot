# OdoBot commands

Use a private chat for guided entry, settings, draft recovery, history,
reports, exports and reminders. Groups accept complete record commands
when permitted. A group reply is visible to every member.

[Command list](#commands-reference) · [Examples](#usage-examples) · [Settings](#personal-settings) · [Groups](#groups)

## Commands reference

| Command | Description |
|---------|-------------|
| `/start` | Open the main menu in private chats |
| `/help` | Browse commands and examples in private chats |
| `/source` | Download the source archive for the running release |
| `/license` | Read the license, warranty notice and source link |
| `/vehicle` | Select active vehicle via inline keyboard |
| `/fuel <odo> <quantity> <cost> [options]` | Log a fuel fill-up with optional `--date YYYY-MM-DD`, `--missed` and `--partial` |
| `/service <odo> "<desc>" <cost>` | Log a maintenance record |
| `/odo <odo>` | Log an odometer reading |
| `/last fuel` | Show latest fuel record |
| `/last odo` | Show latest odometer record |
| `/history [fuel, service, repair, tax or odo] [page]` | Browse private vehicle history |
| `/export csv` or `/export pdf` | Private fuel and maintenance exports |
| `/reminders` | List the active vehicle’s reminders privately |
| `/report` | Private spending and consumption report |
| `/status` | Check LubeLogger connectivity and queue status |
| `/queue` | Show your pending records and failures requiring review |
| `/settings` | Manage private preferences |
| `/lang` | Choose one of eight languages |
| `/cancel` | Cancel active conversation |
| `/resume` | Recover your private draft after a restart |

### Review before saving

By default in private chats, both guided and one-line entries open a review with the
vehicle ID, date and amounts. Tap a pencil to change one value. A fuel flag
toggles immediately in the preview. Enter dates as `YYYY-MM-DD`.

Use **Confirm and save** on the newest preview to send or queue the record.
**Cancel**, a new command or leaving the review discards it. Old confirmation
buttons cannot submit a second copy. Group one-line entries are sent directly.

When guided entry offers a previous reading, reply `=` to reuse it. Otherwise
type the new mileage. Private previews warn about a lower reading or a match
in LubeLogger or your pending queue. Check historical dates and replacement
meters before confirming. If a check times out, you can still queue the entry.

Fuel previews show the price per volume unit to three decimal places. Enter
the **total** paid. For a partial fill-up use `/fuel 45000 20 35 --partial`.
Add `--missed` separately if you skipped recording the previous purchase.

### Recovering a draft

After a restart, send `/resume` first in your private chat. It restores the
next guided question or issues a fresh preview for the original vehicle.
Unconfirmed edits revert to the last validated value. A new command,
navigation or `/cancel` clears the draft. One draft per user stays in SQLite
until discarded, replaced or claimed for delivery. Protect the data directory
and its backups as you would your service history.

After confirmation, check LubeLogger and `/queue` before retrying an interrupted
write. The bot consumes the draft before sending it. See [record corrections](record-corrections.md)
for handling saved entries.

### Usage examples

Send one command per message. The first four examples are alternative ways
to record the same fill-up. Choose one and replace the sample values.

| Task | Telegram message |
| --- | --- |
| Log today's fuel purchase | `/fuel 45000 42.5 78.90` |
| Use comma decimals | `/fuel 45000 42,5 78,90` |
| Enter a past date | `/fuel 45000 42.5 78.90 --date 2026-08-25` |
| Mark a missed previous fill-up | `/fuel 45000 42.5 78.90 --date 2026-08-25 --missed` |
| Log maintenance | `/service 45100 "Oil change" 89.00` |
| Log mileage | `/odo 45200` |
| Check the last fill-up | `/last fuel` |

In private chats, all data-entry commands also work without arguments — the bot will guide you through a step-by-step conversation. During guided `/fuel`, tap the inline `📅 Today` button for the current date, or enter `YYYY-MM-DD` for a past date.

### History and costs

Use `/history repair` or `/history tax` for private, read-only repair and tax
history. The default report and exports cover fuel and maintenance. See
[integration decisions](integrations.md) for expense and file handling.

In a private chat, send `/history service 2` for the second page of maintenance
records. Use `fuel` (default) or `odo` for other records. Pages show up to
eight entries, newest first. `/report` totals fuel and service costs separately.

Consumption includes partial purchases between full tanks. The first purchase
sets the baseline. A missed purchase or meter reset breaks the interval.
Fuel cost per distance uses only complete intervals with known costs. Explicit
currency and unit labels stay separate. Where the server omits them the bot
assumes your display labels, so verify them before interpreting results.

### Vehicle expenses

Send `/report costs` privately for the selected vehicle. The report sums fuel,
maintenance, repairs, upgrades, supplies, taxes and inspections when available.
Use `/report costs 2026` or `/report costs 2026-03` to limit the period.
For two permitted vehicles, try `/report compare 8 costs 2026`.

| Command | Result |
| --- | --- |
| `/report costs chart 2026` | Monthly totals by currency for the selected year. Defaults to the current year. |
| `/report costs compare 2025 2026` | Two calendar years for the active vehicle |
| `/report costs compare 2026-10 2026-11` | Two calendar months for the active vehicle |

Comparisons show the first amount, the second amount and the signed change
(second minus first). A missing amount on one side counts as zero. Check
unavailable categories and excluded rows before interpreting changes.
Category shares use the recorded total in that currency, excluding the purchase.
The bot omits shares for zero totals. When fuel costs are recorded, it also
shows expenses excluding fuel, their monthly average and their cost per kilometre.

The all-time report shows a positive profile purchase price separately and
adds it once to expenses in your configured currency. Other currencies stay
separate. Period reports exclude the purchase. Missing categories are marked
unavailable and invalid rows are counted separately. Empty categories are
omitted. A supply already included in a repair bill may appear twice.
Plans and reminders are excluded.

#### Monthly averages and distance

Running costs exclude the purchase. Each currency has its own total.
The number in parentheses after a monthly label is the divisor in months.

- A valid ISO purchase date excludes earlier expenses and readings.
  All-time averages count calendar months from purchase through the current
  month. If the date is missing or unreadable, counting starts with the
  first recorded expense.
- A past year uses 12 months. The current year includes January through
  the current month. A monthly selection uses one month. Months without
  expenses count, including partial months.
- The all-time ownership average includes the purchase price once in the
  configured currency. It does not account for resale or depreciation.
- Distance uses the first and last valid **Odometer** readings within the
  period, starting on or after purchase. Fuel and repair readings are ignored.
  Check the two dates in the report. An all-time distance is approximate
  when the first reading is later than purchase or the purchase date is unknown.
  Earlier expenses within the selected period still count.
- A rate requires two readings with a positive difference and consistent
  units. A decrease between dates suppresses the rate. Miles convert at
  1.609344 km per mile. Check `/history odo` if no rate appears.
- The all-time acquisition rate divides purchase plus recorded running
  expenses by the same distance. Fuel and non-fuel rates exclude the purchase.

For example, €120 in expenses over three months and 600 km gives €40 per
month and €0.200 per km. With a €900 purchase the ownership average is €340
per month.

#### Financial PDF

Send `/report costs pdf` for all dates, `/report costs pdf 2026` for a year
or `/report costs pdf 2026-03` for a month. The bot creates the PDF in memory
for one permitted vehicle and sends it as protected content in the private
chat. The summary uses the same calculations as the text report.
A doughnut chart shows each currency's category shares. Monthly
bars use separate scales for each category and currency. The existing
`/export pdf` remains a fuel and maintenance report.

### Fuel and maintenance

Use `/report 2026-03` for March or `/report 2026` for a calendar year.
Both ends of each full-tank interval must fall inside the requested period.
`/report chart 2026` plots monthly spending on independent category and
currency scales. Missing months have no rows. Without a year, the chart
uses your local year.

`/report compare 8 2026` shows your current vehicle and vehicle 8 separately.
Both must be allowed. The command leaves your active selection unchanged.

Use `/export csv 2026-03` for spreadsheet rows or `/export pdf 2026` for a
summary with monthly bars. Omit the period for all available dates. Exports
include fuel and service data. They are built in memory and sent as protected
Telegram documents in your private chat. Keep downloaded copies private.
Use a shorter period if a file exceeds the export limit.

### Reminders

Send `/reminders` in private to see current LubeLogger reminders for your
active vehicle. A filled circle indicates a due date or mileage threshold
has been reached. A hollow circle indicates an upcoming reminder. Manage
completion in LubeLogger. See the [API assessment](reminder-api.md).

Use `/reminders on` privately for the selected vehicle. Every 15 minutes
the bot checks local due dates and server-reported remaining distance.
It remembers delivered targets across restarts. `/reminders snooze 24`
pauses delivery for 24 hours (1–720) and repeats still-due items afterwards.
`/reminders off` deletes this vehicle’s subscription and delivery history.
Switching vehicles keeps subscriptions. Access checks apply on every cycle.
The bot records a delivery before sending and retries reported failures.
A crash during a send can skip that alert.

After enabling notifications, use these optional settings per vehicle.
All three start disabled. Replace the last argument with `off` to disable one.

- `/reminders quiet 22-07` pauses all notices from 22:00 until 07:00 in
  your configured time zone (whole hours, 00–23). The bot checks current
  conditions again when quiet hours end.
- `/reminders monthly on` sends the previous calendar month’s fuel and
  service summary on the next eligible check and once per month afterwards.
- `/reminders outages on` reports a failed LubeLogger API check once and
  reports recovery. Check credentials and connectivity if it fails.
  The bot must be running and able to reach Telegram to deliver notices.

### Groups

By default, use `/status@your_bot` or `/odo@your_bot 45200` in a group. Replace `your_bot` with the actual username. Matching ignores case. Ordinary messages and commands for other bots are ignored. Enter fuel, service and odometer records in a single message. Use a private chat for guided entry.

`ALLOWED_USER_IDS` applies to messages and buttons in every chat. `ALLOWED_CHAT_IDS` optionally restricts groups and supergroups. By default, an empty list permits authorized users in any group unless family rules restrict it. Group members can read replies. Set `GROUP_MODE=disabled` for private use.

Only the sender of `/vehicle@your_bot` or `/lang@your_bot` can use its
buttons in the original group message. A selection works once and expires
after 15 minutes. Each chat retains up to 32 pending prompts in memory.
After a restart, upgrade or expired selection, send the command again.

### Family and vehicle access

For shared installations, the operator can restrict which users can use
each group and which vehicles they can access. See the [configuration
examples](configuration.md#family-and-vehicle-access). These rules
also apply to vehicle overrides and restored drafts. Group replies remain
visible to all members, including people who cannot use the bot.

## Private chat menu

Send `/start` to choose a vehicle, check recent records, inspect connectivity
and queued entries, switch languages or open help. **Back** reopens the
selector after a choice. **Main menu** returns to the start screen.

Choose **My vehicle** for the latest odometer reading and fill-up. If
LubeLogger is offline, the card shows the saved vehicle ID. If the vehicle
was removed, use **Choose vehicle** to select another one.

Tap **Add fuel**, **Add service** or **Add mileage** to start guided entry.
**Back** discards the draft and reopens the card. If you have switched
vehicles since opening a card, reopen **My vehicle** to get current buttons.

Open **Help** and tap a command for a copyable example. Viewing an example
does not send it. Replace the sample values before submitting it.

You can also send `/fuel`, `/service` or `/odo` without arguments for guided entry.
Only one draft is active. Starting another command from the list, returning
to the menu or choosing **Cancel** discards unfinished input. Saved and
queued records are unaffected. Use the latest prompt for fuel answers.

At startup the bot registers the same commands used by `/help`. Telegram
uses its client language for the command list (English fallback).
On first contact, new profiles use the Telegram language when supported.
Existing profiles keep their saved language after an upgrade. Use `/lang`
to change replies, buttons, reports and display formats. If registration
fails, typed commands remain available. See the [language matrix](localization.md)
for examples. Keep dates in commands in `YYYY-MM-DD` format.

## Personal settings

Open `/settings` privately. Settings are stored per Telegram account in SQLite.
Pin the current vehicle as a favorite, then use `/vehicle` to switch temporarily.
Choose **Use** in settings to return to the favorite.

Tap **Display units** and cycle each label to match LubeLogger. **Default**
inherits the server label. Numbers and currencies are never converted.

**Review every entry** is the default in private chats. Choose **Review on
warnings only** for immediate submission when history checks succeed without
warnings. This skips field editing on those entries. Group commands remain
direct. Resetting personal settings preserves language and active vehicle.

Choose **Record time zone** for common zones, or send
`/settings tz Europe/Riga` with an IANA zone. **Default** follows the server
`TZ`. This controls today and future-date validation for your records.
Stored dates are unchanged.

Under **Favorite actions**, tap actions in the order you want them to appear.
Tap again to remove one. Open `/start` with a vehicle selected to see the
shortcuts and vehicle ID. Reopen the menu after changing vehicles.

### Export and restore

In a private chat, choose **Settings → Export settings**. Save the resulting
`/settings import` command privately. Send it back to preview the language,
favorite vehicle ID, labels, time zone, shortcuts and confirmation mode.
Check the ID on the target server and tap **Apply settings** to replace those
preferences. The active vehicle stays unchanged.

An export excludes credentials, access rules, drafts, history and queued
records. It contains personal choices and may include a vehicle ID. Avoid
sharing it in a group. A backup with an unsupported version, unknown field
or forbidden favorite is rejected.
