# Branch `3dp`, format 1.0

3D printing. Program record `3dp.json` (`common-rules.md`).

| Key of `3dp.json` | File it names |
| --- | --- |
| `plate` | `plate/plate.json` |
| `settings` | `settings/slice.txt` |
| `printer` | identifier of a printer profile (not a file) |
| `filament` | identifier of a filament (not a file) |
| `printer_profile` | `profiles/printer.txt`, at most 16 KiB |
| `start_gcode`, `end_gcode` | `blocks/start.gcode`, `blocks/end.gcode`, at most 256 KiB |
| `program` | `programs/<name>`, a file of `taken/` or of `origin/` |

Parts that are not an imported or taken model are stored as `plate/part-NN.3mf` (3MF). Models are STL, OBJ or 3MF; programs are G-code (`gcode`, `gco`, `g`) or binary G-code (`bgcode`).

## plate/plate.json

Schema: `schemas/3dp-plate.schema.json`. `{"parts":[{"file","name","pos","rot","scale"}]}`: `file` a name inside the branch; `pos` `[x, y]` in millimetres (within 10000 either way) or null for a part never placed; `rot` three angles in degrees (-360 to 360); `scale` three factors. A writer MUST NOT clip a value to fit; a value out of range refuses the record.

## Text files

`settings/slice.txt` and `profiles/printer.txt` are the settings and printer-profile text formats of PHOENIX-3DP; their keys are not fixed by this version. A start or end block is UTF-8 text without control characters other than tab, carriage return and line feed. A printer profile carried by a project can only lower the limits of the same printer.

## Behaviour

A program that changes parts, settings, printer, filament or blocks MUST drop the `program`, which no longer belongs to the work. Nothing is sent to a printer from a project.
