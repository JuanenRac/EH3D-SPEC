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

The three `.cfg` files are the settings formats of PHOENIX-LASER (UTF-8 text, a byte order mark is accepted); their keys are not fixed by this version. `laser.cfg` MUST NOT hold `server_token`. A program that opens a project MUST NOT let its settings loosen the limits, interlocks or forbidden zones of the person.
