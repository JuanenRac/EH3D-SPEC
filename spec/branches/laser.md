# Branch `laser`, format 1.0

Laser work. Program record `laser.json` (`common-rules.md`).

| Key of `laser.json` | File it names |
| --- | --- |
| `drawing` | `drawing/<name>`, a file of `taken/` or of `origin/` |
| `settings` | `settings/laser.cfg` |
| `materials` | `settings/materials.cfg` |
| `objects` | `settings/objects.cfg` |
| `programs` | list of `programs/<name>` |
| `air` | `settings/air.json` |

`air.json` keeps what the person chose for the air assist of single layers: a JSON object in which the name of a member is the NAME of a layer (as in `[layer NAME]` of `laser.cfg`) and its value is `true` or `false`. A layer that is not named does what the settings say. A program that does not use the file keeps it; one that reads it refuses a file that is not such an object. It is at most 256 KiB, and like `laser.cfg` it switches nothing on unless `air_command` of the machine names a word.

Drawings are SVG, DXF, LBRN2, LBRN, or HP-GL (`plt`, `hpgl`). Programs are G-code, at most 256 MiB; settings files at most 4 MiB.

The three `.cfg` files are specified in [`../formats/laser.md`](../formats/laser.md). `laser.cfg` MUST NOT hold `server_token` or `server_station_key`. A program that opens a project MUST NOT let its settings loosen the limits, interlocks or forbidden zones of the person.
