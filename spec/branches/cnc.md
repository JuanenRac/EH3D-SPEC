# Branch `cnc`, format 1.0

Milling and routing. Program record `cnc.json` (`common-rules.md`).

| Key of `cnc.json` | File it names |
| --- | --- |
| `program` | `programs/<name>`, a file of `taken/` or of `origin/` |
| `drawing` | `drawing/<name>`, a file of `taken/` or of `origin/` |
| `tools` | `settings/tools.txt` |
| `motion` | `settings/motion.txt` |

Programs are G-code (`nc`, `ngc`, `gcode`, `gco`, `tap`, `cnc`), at most 64 MiB, read byte by byte (any code page). Drawings are DXF, SVG or HP-GL (`plt`, `hpgl`, `hgl`).

`tools.txt` and `motion.txt` are the tool-table and motion formats of PHOENIX-CNC; their keys are not fixed by this version. UTF-16 is refused. `motion.txt` MUST NOT hold `klipper.api_key`. The settings of a project are never applied to a machine by opening it.
