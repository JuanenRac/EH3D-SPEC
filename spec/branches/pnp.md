# Branch `pnp`, format 1.0

Pick and place. Program record `pnp.json` (`common-rules.md`).

| Key of `pnp.json` | File it names |
| --- | --- |
| `parts` | `parts/<name>` (table of parts) or a file of `taken/` |
| `bom` | `bom/<name>` or a file of `taken/` |
| `feeders` | `feeders/<name>` or a file of `taken/` |
| `config` | `settings/machine.cfg` |

An import keeps one original per kind in `origin/<kind>/<name>` with `origin/<kind>/report.json` (`kind`: `parts`, `bom`, `feeders`), and `origin/report.json` is the report of the last import.

Tables are UTF-8 text (CSV; a position file MAY also be a KiCad `.pos`). UTF-16 and Latin-1 are refused. The columns and the keys of `machine.cfg` are those of PHOENIX-PNP and are not fixed by this version. `machine.cfg` MUST NOT hold `server_token`.
