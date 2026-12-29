# Branch `pcb`, format 1.0

The electronic board. No program record.

| File | Content |
| --- | --- |
| `board.json` | The board model, canonical JSON. |
| `schematic.json` | The schematic model, canonical JSON. |
| `outline2d.json` | The artifact `outline2d`, version 1. Belongs to the board: a writer that saves a board without a new one MUST remove the old one. |
| `origin/source.<ext>` | The file a design was imported from. |
| `origin/report.json` | Its report, canonical JSON (chapter 3.3). |

Every file is optional. A writer keeps the files it does not know.

## Common types

* Lengths are integers in nanometres. Angles are integers in millionths of a degree, within one full turn either way, positive counter-clockwise.
* A point is `{"x_nm": int, "y_nm": int}`.
* An identifier (`Id`) is a UUID string; maps keyed by identifier are JSON objects.
* A path is a list of segments `{"kind":"line","start":P,"end":P}` or `{"kind":"arc","start":P,"end":P,"sweep":angle}`.
* Optional members and empty lists or maps shown as "optional" are left out when empty.

A reader MUST ignore members it does not know, in every object of the board and schematic models, and a writer MUST keep them. (PHOENIX-PCB releases made before this rule refuse them, see chapter 8.)

## board.json

Schema: `schemas/pcb-board.schema.json`.

| Member | Type |
| --- | --- |
| `name` | string |
| `outline` | points, a closed polygon |
| `outline_cutouts` | optional, list of polygons |
| `outline_arcs` | optional, `{edge, sweep}`: the outline edge that starts at corner `edge` is an arc |
| `cutout_arcs` | optional, `{cutout, edge, sweep}` |
| `layers` | Id to `{name, kind, side?}`; kind: `copper`, `silkscreen`, `solder_mask`, `paste`, `outline`, `documentation`; side: `top`, `bottom` |
| `copper_stack` | optional, layer Ids from top to bottom |
| `nets` | Id to `{name}` |
| `footprints` | Id to `{name, pads: Id to pad}` |
| `components` | Id to `{refdes, value, symbol?, footprint, at, rotation, side}` |
| `pad_nets` | list of `{component, pad, net}` |
| `tracks` | Id to `{net, layer, width, path}` |
| `vias` | Id to `{net, at, drill, diameter, from_layer, to_layer}` |
| `zones` | Id to `{net, layer, outline, clearance, cutouts?}` |
| `silkscreen` | optional, Id to `{kind:"text", layer, at, text, height, stroke, rotation, mirrored?}` or `{kind:"stroke", layer, width, path}` |
| `test_points` | optional, list of `{component, pad}` |
| `dimensions` | optional, Id to `{layer, kind, from, to, third?, offset, text_height, stroke}`; kind: `aligned`, `horizontal`, `vertical`, `radius`, `diameter`, `angle` |
| `zone_priorities` | optional, zone Id to integer |
| `zone_reliefs` | optional, zone Id to `{connection?, thermal_gap?, spoke_width?, spokes?}`; connection: `thermal`, `solid`, `none` |
| `net_ties` | optional, Id to groups of pad names |
| `net_tie_copper` | optional, Id to `{layer, points, width, filled?}` |

A pad is `{number, shape, at, rotation, drill?, layers, roundness?, plated?, slot?, margins?, copper?}`. `shape` is `{"shape":"circle","diameter"}`, `{"shape":"rect","width","height"}` or `{"shape":"oblong","width","height"}`. `plated` is true when left out. `slot` is `{length, upright?}`, `margins` is `{mask?, paste?}`, `copper` is `{form?, offset?}` with `form` one of `{"form":"chamfered","ratio","corners"}`, `{"form":"octagon"}`, `{"form":"trapezoid","dx","dy"}`, `{"form":"custom","points"}`.

## schematic.json

Schema: `schemas/pcb-schematic.schema.json`.

`name`; `symbols` Id to `{name, pins: Id to {number, at?}}`; `parts` Id to `{refdes, value, symbol, footprint?, placement?}` with placement `{sheet, at, rotation}`; `nets` Id to `{name, pins:[{part, pin}]}`. Optional maps: `sheets` `{name, width, height}`; `wires` `{sheet, path}`; `pin_kinds` pin Id to `input`, `output`, `bidirectional`, `tri_state`, `passive`, `power_in`, `power_out`, `open_collector`, `not_connected`; `labels`, `power_ports` `{sheet, at, name}`; `junctions` `{sheet, at}`; `mirrored` list of Ids; `sheet_blocks` `{sheet, child, name, at, width, height}`; `hier_pins` `{block, name, dir, at}`; `sheet_ports` `{sheet, name, dir, at}`; `buses` `{sheet, at, spec, path?}`; `bus_entries` `{bus, at, member}`; `bus_aliases` `{name, members}`; `bus_join` `pins` or `name`.

`dir` is `input`, `output`, `bidirectional` or `passive`.

## outline2d.json

Schema: `schemas/outline2d.schema.json`. One line of JSON with sorted keys, lengths in nanometres in the frame of the board, `y` upwards as seen from the component side.

| Member | Meaning |
| --- | --- |
| `artifact` = `"outline2d"`, `version` = 1 or 2, `units` = `"nm"` | required |
| `outline` | required, `[x, y]` pairs, at least three |
| `cutouts` | version 2: holes of the board with a shape of their own, a list of outlines like `outline`; at most 10000 |
| `keepouts` | version 2: areas where something is forbidden, `{kind, side, outline, height?}`; at most 10000 |
| `thickness` | required |
| `tallest` | optional, tallest part of the top face |
| `holes` | `{id?, name, x, y, diameter}` (unplated holes) |
| `parts` | `{name, x, y, width, depth, height, side}`; `x, y` the lower left corner; `side` `top` (default) or `bottom` |
| `connectors` | `{name, edge, at, width, height, above}`; `edge` `front`, `back` (smallest and largest `y`), `left`, `right` |

`kind` of a keep-out is `route` (copper), `via` or `place` (parts); `side` is `top`, `bottom`, `both`, `inner` or `all` (default). `height`, only of use with `place`, is the tallest part allowed; without it no part is.

**Version 2** (specification 1.2) is version 1 with `cutouts` or `keepouts`. A writer MUST write 2 when it has either, and 1 when it has none: a reader of version 1 then refuses the artifact and cannot make a board, or a box for it, without its cutouts. The artifact version is not the format of the branch, which stays 1.0; `artifact_version` of a reference (2.7) is that of the file.

A reader MUST refuse a `version` it does not know and SHOULD ignore unknown members. At most 10000 parts and 1000 connectors; names at most 64 characters.
