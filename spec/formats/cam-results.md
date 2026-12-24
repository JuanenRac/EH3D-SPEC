# Result files of `drillpro`, `routepro`, `isocam`, `stencilcam` and `gerberviewer`, format 1.0

The layout of these branches and the names of the results are in `../branches/manufacturing-results.md`.

## Plans: `drillpro/result/drill-*.txt` and `routepro/result/route-*.txt`

A plan is a report for a person of what a job would do, worked out without a machine. It is not a machine program, and nothing in it is run. A program that keeps other plans of the branch copies them byte for byte and does not read them.

| Property | Value |
| --- | --- |
| Encoding | UTF-8, no byte order mark |
| Lines | LF, with one LF after the last line |
| Comments | None |
| Columns | None; one fact on each line, as free text |

A plan starts with fixed lines in English, `key: value`, in this order.

| Line (drill) | Line (route) | Type | Meaning |
| --- | --- | --- | --- |
| `file` | `file` | text | File name of the layer, without folders |
| `holes` | `paths` | whole number | Holes or paths planned |
| `tools` | `pens` | whole number | Different tools or pens used |
| `steps` | `steps` | whole number | Items of the planned motion |
| `left out` | `left out` | whole number | Holes or paths not planned |
| `repeats left out` | | whole number | Present only when above 0 |
| `tool N: H holes, D mm of travel` | | tool number, count, mm with 1 decimal | One line for each tool, only when asked for (`--per-tool`) |

The summary follows. Its words are in the language of the screen or of `--lang` (`en`, `es`, `it`, `de`, `fr`, `pt`, `zh`, `ja`), so a reader MUST NOT depend on them. It holds, in order:

1. a title line;
2. the number of holes or paths;
3. the number of tools;
4. the size as `width x height` in mm with 1 decimal, only when there is something to measure;
5. the time, as `42 s`, `3 min 05 s` or `1 h 02 min`;
6. the reach of the axes, as `X a .. b   Y c .. d   Z e .. f` in mm with 1 decimal;
7. a line that says the plan stays inside the course of the machine, only when it does;
8. zero or more warning lines.

The format has no version mark, no defaults and no keys that a reader looks up, so there is no rule for unknown or repeated ones. A plan holds no secret.

The time, reach and warnings depend on the machine file and settings of the computer that made the plan. These are not stored in the project, and a change to them does not make a plan out of date. A plan that leaves the course of the machine can be kept; only `drillpro-plan project plan --check` then keeps nothing.

Example (`drillpro/result/drill-board.txt`; the summary lines are shown for illustration):

```
file: board.drl
holes: 42
tools: 3
steps: 130
left out: 0
<summary title>
<holes>: 42
<tools>: 3
<size>: 76.2 x 50.8
<time>: 3 min 05 s
<reach>: X 0.0 .. 80.0   Y 0.0 .. 55.0   Z 0.0 .. 3.0
<inside the course>
```

## `isocam/result/iso-*`

A machine program for one copper layer. `.nc` is G-code text. It starts with the comment lines `; generator:`, `; units:`, `; source:` (file name and SHA-256) and `; tools:`, then `G21` (mm) or `G20` (inch), `G90`, the spindle and motion commands (`G0`, `G1`, with arcs as `G2` and `G3` when arc fitting is on), comments in parentheses, `M5` and `M0` for a change of tool by hand, and ends with `M5`, `M2`. A command line run with `--plt` makes `.plt` instead, an HP-GL plot (`IN;`, `SPn;`, `PU`, `PD`, optionally `VS`) in plotter units, 40 to the millimetre unless `hpgl_units_per_mm` says otherwise. The window of the program keeps only `.nc`.

## `stencilcam/result/stencil-*`

The cutting paths of one paste layer. `.nc` is G-code for a laser, in millimetres: header comment lines, `G21`, `G90`, a feed, then for each opening `G0`, `M3 S`, an optional `G4 P` wait, `G1` moves and `M5`, and `M2` at the end. A command line run with `--plt` makes `.plt` instead, an HP-GL plot that starts with `IN;SP1;`, uses 40 units to the millimetre and ends with `PU0,0;SP0;`. The window of the program keeps only `.nc` in a project.

## `gerberviewer/result/layers.svg`

One SVG picture (no XML declaration) of the layers of the job, in UTF-8. The `viewBox` is in millimetres, a rectangle of color `#10141a` is the background, and each layer is one group `g`, in drawing order from the bottom, with the layer name as `id`, its color, its opacity (0 to 1) and `transform="scale(1,-1)"`, so that Y points up. It is a picture only, not a manufacturing file.
