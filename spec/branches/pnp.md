# Branch `pnp`, format 1.0

Pick and place. Program record `pnp.json` (`common-rules.md`).

| Key of `pnp.json` | File it names |
| --- | --- |
| `parts` | `parts/<name>` (table of parts) or a file of `taken/` |
| `bom` | `bom/<name>` or a file of `taken/` |
| `feeders` | `feeders/<name>` or a file of `taken/` |
| `config` | `settings/machine.cfg` |

An import keeps one original per kind in `origin/<kind>/<name>` with `origin/<kind>/report.json` (`kind`: `parts`, `bom`, `feeders`), and `origin/report.json` is the report of the last import.

The tables and `machine.cfg` are specified in [`../formats/pnp.md`](../formats/pnp.md). `machine.cfg` MUST NOT set `server_token`, `server_station_key`, `node_head_token` or `node_feeder_token`.
