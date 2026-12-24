# Branch `laser`, format 1.0

Laser work. Program record `laser.json` (`common-rules.md`).

| Key of `laser.json` | File it names |
| --- | --- |
| `drawing` | `drawing/<name>`, a file of `taken/` or of `origin/` |
| `settings` | `settings/laser.cfg` |
| `materials` | `settings/materials.cfg` |
| `objects` | `settings/objects.cfg` |
| `programs` | list of `programs/<name>` |

Drawings are SVG, DXF, LBRN2, LBRN, or HP-GL (`plt`, `hpgl`). Programs are G-code, at most 256 MiB; settings files at most 4 MiB.

The three `.cfg` files are specified in [`../formats/laser.md`](../formats/laser.md). `laser.cfg` MUST NOT hold `server_token` or `server_station_key`. A program that opens a project MUST NOT let its settings loosen the limits, interlocks or forbidden zones of the person.
