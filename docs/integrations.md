# Integration decisions

## Record types

Reviewed the [LubeLogger API](https://docs.lubelogger.com/Advanced/API/)
and server revision `b515838b`. Verify routes on the installed server before rollout.

- [Repairs](https://github.com/hargata/lubelog/blob/b515838bf084d5c26a759b1d33ed476df6d93db8/Controllers/API/RepairController.cs)
  have a vehicle-scoped GET. Use `/history repair` to read date, description,
  mileage and cost. Adding a write would also require queue migration,
  reconciliation and a matching permission test.
- [Taxes](https://github.com/hargata/lubelog/blob/b515838bf084d5c26a759b1d33ed476df6d93db8/Controllers/API/TaxController.cs)
  support `/history tax` without requiring mileage.
- `/report costs` sums each vehicle ledger’s recorded cost once per row.
  Supply quantity is not a multiplier. The API does not provide a reliable
  cross-ledger key to reconcile supplies with repair bills. The report warns
  about possible overlap. The optional `/api/vehicle/inspectionrecords` route
  is not present in every server version. A failed read leaves that category
  unavailable. The all-time purchase price comes from the matching vehicle’s
  `purchasePrice` in `/api/vehicles`.
- Attachments appear in record metadata. The
  [temporary file API](https://github.com/hargata/lubelog/blob/b515838bf084d5c26a759b1d33ed476df6d93db8/Controllers/APIController.cs)
  alone does not establish ownership. Leave files in LubeLogger pending a
  vehicle-scoped download contract, size and format limits, explicit user
  consent and deletion rules for Telegram copies.

Run `uv run pytest -k 'history_extra or extra_history'` to verify the two
GET routes, private chat boundary and exclusion of notes and file metadata.

## Deployment and energy

**Multiple servers.** Run one instance per LubeLogger server. Copy the
Compose file into separate directories with separate `.env` files, bot
tokens, API credentials and allowlists. Use distinct project names
(`docker compose -p fleet-a up -d` and `docker compose -p fleet-b up -d`).
Verify the volume names with `docker compose -p fleet-a config --volumes`
and inspect the resolved mounts before starting. On TrueNAS use separate
datasets. Keep project names stable during upgrades. Sharing a DB could
route queued writes to the wrong server. A single bot would need server IDs
in credentials, queues, drafts, subscriptions and access rules.

**Charging.** The server handles electric vehicles through its
[gas record API](https://github.com/hargata/lubelog/blob/b515838bf084d5c26a759b1d33ed476df6d93db8/Controllers/API/GasController.cs).
For an electric fleet set `VOLUME_UNIT=kWh` and confirm the server uses
the same units. Only compare equivalent full charges. Partial charges
accumulate between full readings. Mixed fleets need vehicle-specific
labels when the API omits units. Avoid inferring energy from a vehicle name.

Run `uv run pytest -k 'independent_servers or energy_isolation'` to check
isolated state and the boundary between explicit kWh and litre readings.

**Home Assistant.** Merge the [sensor example](../examples/home-assistant.yaml)
into the [REST integration](https://www.home-assistant.io/integrations/rest/).
Replace the sample URL with a trusted internal HTTPS address. Give each
server a different unique ID. Check configuration before reloading.
The server [health response](https://github.com/hargata/lubelog/blob/b515838bf084d5c26a759b1d33ed476df6d93db8/Models/API/ServerHealth.cs)
can be pass, degraded or fail. Treat unavailable and unknown as inconclusive.
A failed HTTP request may leave the sensor unavailable. This check covers
server health only. Keep the endpoint private and avoid forwarding vehicle
data or credentials to the sensor.

## Interaction and priorities

The fork had zero public non-PR [issues](https://github.com/alexalexandrow/odobot/issues)
across open and closed states on 2026-12-13. Demand is unknown for every
candidate. The [request form](../.github/ISSUE_TEMPLATE/feature_request.yml)
asks for the workflow, integration and frequency. Review distinct requests
and recurring use cases before scheduling work. This order favors supported
interfaces, limited exposure and low maintenance.

| Rank | Candidate | API fit | Maintenance | Decision |
| --- | --- | --- | --- | --- |
| 1 | Repairs | Scoped GET | Low | Keep read-only history |
| 2 | EV charging | Gas records | Medium | Verify per-vehicle energy units before mixed-fleet support |
| 3 | Expenses | Separate record types | Medium | Keep tax history, define duplicate cost rules first |
| 4 | Home Assistant | Health GET | Low | Offer the optional sensor outside the bot |
| 5 | Multiple servers | Separate clients | High | Use separate deployments |
| 6 | Webhooks | Server-wide events | High | Keep polling and test event isolation before accepting pushes |
| 7 | Attachments | Metadata and uploads | High | Keep private files in LubeLogger |
| 8 | Telegram Mini App | Separate web frontend | High | Wait for a workflow that chat cannot handle well |

[LubeLogger webhooks](https://docs.lubelogger.com/Advanced/Webhook/) send
events from multiple vehicles to one receiver. Before adding an inbound
service, require authenticated delivery, replay handling, a bounded queue
and per-recipient vehicle authorization. Consider a scoped outbound event
connection first. Current installations need no inbound port.

A [Telegram Mini App](https://core.telegram.org/bots/webapps) would require
HTTPS hosting, backend validation of fresh signed launch data, the existing
allowlists on every operation and a browser test matrix. Keep credentials
on the server. Revisit when repeated requests for a multi-step workflow
justify operating another service.
