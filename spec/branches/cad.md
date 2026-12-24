# Branch `cad`, format 1.0

The mechanical design (enclosure). No program record.

| File | Content |
| --- | --- |
| `project.phoenixproj` | The design, byte for byte as the program saves it. |
| `board/outline2d.json` | Copy of the board the box was made from, with a reference to `pcb` (artifact `outline2d`, version 1). |
| `export/solid.stl`, `export/panels.dxf`, `export/panels.svg` | Files handed to other programs. |
| `mounts2d.json` | The artifact `mounts2d`, version 1. |
| `origin/<name>`, `origin/report.json` | Original of an import and its report. |

The program also writes `docs/cad` (documents with their index) and `common/meta/meta.json`.

## project.phoenixproj

A text envelope, not JSON:

```
PHOENIX-CAD-PROJECT 1
domain <name> <critical|optional> <length>
<exactly length bytes>
```

One header line with the version of the envelope, then, for each domain in name order, the `domain` line, `length` bytes and a line end. A reader keeps unknown domains byte for byte; a file with an unknown **critical** domain is opened read-only; a newer envelope version is refused. The contents of the domains are defined by the program and are not fixed by this version of the specification.

## mounts2d.json

Schema: `schemas/mounts2d.schema.json`. `{"artifact":"mounts2d","version":1,"units":"nm","mounts":[...]}`, each mount `{id, name, x, y, bore_diameter, outer_diameter, height, board_hole?}` in the frame of the board. The board program MAY read it and change its own branch; the CAD program never writes `pcb`.

## Encryption

`cad` and `docs/cad` MAY be encrypted (chapter 4).
