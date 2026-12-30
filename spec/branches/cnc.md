# Branch `cnc`, format 1.0

Milling and routing. Program record `cnc.json` (`common-rules.md`).

| Key of `cnc.json` | File it names |
| --- | --- |
| `program` | `programs/<name>`, a file of `taken/` or of `origin/` |
| `drawing` | `drawing/<name>`, a file of `taken/` or of `origin/` |
| `tools` | `settings/tools.txt` |
| `motion` | `settings/motion.txt` |

`figures` names no file. It is a text that says, for single closed shapes of the drawing, whether the fill goes inside them or only their outline is followed: `1=inside,2=outline`. The closed shapes of more than two points are numbered from 1 in the order of the drawing. A shape that is not named does what `import_fill` of `motion.txt` says, and a part that is not understood is left out. A program that puts another drawing in the branch MUST NOT keep the choices of the one before.

Programs are G-code (`nc`, `ngc`, `gcode`, `gco`, `tap`, `cnc`), at most 64 MiB, read byte by byte (any code page). Drawings are DXF, SVG or HP-GL (`plt`, `hpgl`, `hgl`).

`tools.txt` and `motion.txt` are specified in [`../formats/cnc.md`](../formats/cnc.md). UTF-16 is refused. `motion.txt` MUST NOT hold `klipper.api_key`. The settings of a project are never applied to a machine by opening it.
