# Text files of branch `pnp`

This chapter specifies `settings/machine.cfg`, `parts/<name>`, `bom/<name>` and `feeders/<name>` (branch record and layout: `branches/pnp.md`). A file of `taken/` that `pnp.json` names as parts, BOM or feeders follows the same rules as its folder counterpart. `<name>` MUST be a valid entry name of the container. `origin/` holds the imported originals byte for byte and is not specified here.

| File | Content | What an import stores |
| --- | --- | --- |
| `parts/<name>` | parts table (CSV) or KiCad `.pos` | converted table `parts/<stem>.csv` |
| `bom/<name>` | bill of materials (CSV) | the original bytes |
| `feeders/<name>` | feeder table (CSV) | the original bytes |
| `settings/machine.cfg` | `key = value` lines | the original bytes (saved, not imported) |

## 1. Common rules

### 1.1 Encoding and size

All four files are UTF-8. A UTF-8 byte order mark is accepted and ignored. A reader MUST refuse UTF-16 (byte order mark or any NUL byte), Latin-1 and any other invalid UTF-8 (`PHOENIX-PNP-072`).

A table is at most `max_file_bytes` bytes (default 16 MiB). `machine.cfg` is at most 262 144 bytes. A table whose reading takes longer than `read_max_ms` is refused (`PHOENIX-PNP-073`); the KiCad, parts CSV and record readers check this.

### 1.2 CSV

The following applies to the three tables, except the KiCad `.pos` form.

- **Delimiter.** Comma, semicolon or tab, chosen from the header line, counting only characters outside quotes: tab if tabs outnumber both others, else semicolon if semicolons outnumber commas, else comma.
- **`sep=` hint.** A first line `sep=,`, `sep=;` or `sep=` followed by a tab (any case) is not a row, and it sets the delimiter.
- **Quoting.** A field that begins with `"` is quoted: it MAY hold the delimiter and line breaks, and `""` stands for one quote. A quote elsewhere in a field is an ordinary character. An unclosed quote is an error.
- **Rows.** Lines end with LF or CRLF. A row whose cells are all empty is skipped.
- **Cells.** Every cell is trimmed, also when quoted.
- **Formula guard.** A writer SHOULD put one `'` in front of a text that a spreadsheet would take for a formula: past any leading `'`, it starts with `=`, `+`, `-`, `@`, tab or CR, is not blank and is not made only of numbers. A reader removes that one `'` from such a cell.
- **Decimal comma.** Where a section below says so, and only when the delimiter is not a comma, a number with exactly one comma between two digits and no point is read with a point.

### 1.3 Numbers

The following holds for the three tables, the KiCad `.pos` form and `machine.cfg`. A decimal number MAY have a sign (`+` or `-`) and an exponent (`1e3`, `-2.5E-1`), and MAY start or end with the point (`.5`, `5.`); `inf` and `nan` are refused. A whole number is digits with, at most, a sign in front (`+5`): no point and no exponent. A comma is a decimal mark only where 1.2 and the sections below say so. A writer SHOULD write plain numbers, without `+` and without an exponent.

## 2. Parts: `parts/<name>`

A reader looks at the first non-blank line. If it starts with `#`, the file is a KiCad `.pos` (2.2); otherwise it is a CSV (2.1). The extension does not matter.

At most 50 000 parts. References are compared exactly (case included); an empty reference, one with a control character or one used twice is an error.

### 2.1 CSV

**Preamble.** Lines above the header are skipped when, within the first 30 lines, a later line holds both a reference column name and an x column name. A preamble line `Units used: mm|mil|mils|in|inch|inches` sets the unit of position columns whose name gives none.

**Comments.** A row whose first field starts with `//` is ignored. `#` is not a comment in a CSV.

**Header.** Names are matched without regard to case; `_` equals a space. Columns MAY be in any order. Unknown columns are ignored. When several columns match, the first one is used. Extra cells in a row are ignored; a row too short to reach a used column is an error.

| Column | Accepted names | Required | Value |
| --- | --- | --- | --- |
| reference | `designator`, `ref`, `reference`, `refdes`, `ref des`, `ref-des`, `part ref`, and `header_reference` | yes | text, non-empty, unique |
| value | `value`, `val`, `comment`, `part value`, and `header_value` | yes | text, may be empty |
| package | `package`, `footprint`, `pattern`, `decal`, and `header_package` | yes | text, may be empty |
| x | `x`, `posx`, `pos x`, `pos-x`, `mid x`, `midx`, `center-x`, `center x`, `centerx`, `center-x(mm)`, `ref x`, `refx`, `ref-x`, and `header_x` | yes | length |
| y | the same names with `y`, and `header_y` | yes | length |
| rotation | `rotation`, `rot`, `angle`, `orientation`, and `header_rotation` | yes | degrees |
| side | `side`, `layer`, `tb`, `top/bottom`, `topbottom`, and `header_side` | yes | side word |
| do not mount | `dnp`, `do not place`, `do not populate`, `do not mount`, `do_not_place`, `not fitted`, `no montar`, and `header_dnp` | no | yes/no word; yes leaves the part out |
| mounted | `fitted`, `populate`, `populated`, `mount`, `mounted`, `montar`, and `header_fitted` | no | yes/no word; no leaves the part out |

The `header_*` names are keys of the configuration (section 5). With `position = center`, the `ref x` group is not accepted; with `position = origin`, the `mid x` and `center x` groups are not accepted. `x`, `posx`, `pos x` and `pos-x` are always accepted. If there is a "do not mount" column, a "mounted" column is ignored.

**Lengths.** A position column name MAY end in a unit, `(mm)`, `(mil)`, `(mils)`, `(in)`, `(inch)`, `(inches)` or the same in `[ ]`. A cell MAY carry its own unit (`mm`, `mil`, `mils`, `thou`, `in`, `inch`, `inches`), which overrides the column. A bare number with no other indication is in millimetres (`import_unit` does not apply). The result MUST be finite and within 10 000 mm of zero. Decimal comma accepted (1.2).

**Rotation.** A finite number, optionally followed by `deg` or the degree sign, reduced to 0 up to 360. Decimal comma accepted. For bottom parts the rule `bottom_rotation` is then applied (`keep`: a; `mirror`: 360 - a; `half_turn`: a + 180).

**Side words** (any case). Top: `top`, `t`, `front`, `f`, `f.cu`, `toplayer`, `top layer`, `top_layer`. Bottom: `bottom`, `bot`, `b`, `back`, `b.cu`, `bottomlayer`, `bottom layer`, `bottom_layer`. Anything else is an error.

**Yes/no words** (any case). Yes: `yes`, `y`, `true`, `1`, `x`, and `dnp_yes_words`. No: `no`, `n`, `false`, `0`, `-`, and `dnp_no_words`. An empty cell means the part is mounted. Any other word, or a word in both lists, is an error.

### 2.2 KiCad `.pos`

- Blank lines are ignored. Lines starting with `#` are comments. `;` and `//` are not.
- Unit: a comment whose text after the `#` signs is `unit`, then `=` or `:`, then a unit word (`mm`, `mil`, `mils`, `in`, `inch` or `inches`, any case) sets the unit of the rows that follow. The default is millimetres. Another word there is an error. (Informative: PHOENIX-PNP before 0.2.7 reads `mil` as millimetres.)
- Every other line has exactly 7 fields separated by white space: `Ref Val Package PosX PosY Rot Side`. A field with spaces is in double quotes (`""` for a quote).
- `PosX`, `PosY`: plain numbers without a unit suffix, within 10 000 mm. `Rot` and `Side`: as in 2.1. `bottom_rotation` applies.
- There is no mounting column: every part is mounted.

The `#` first line is what identifies the format, so a stored `.pos` MUST start with a comment line.

### 2.3 Table written by an import

An import of a CSV, EAGLE or KiCad file stores `parts/<stem>.csv`: UTF-8 without byte order mark, LF, comma, header `ref,val,package,x,y,rot,side,dnp`. `x` and `y` are millimetres with at most four decimals, `rot` is 0 up to 360, `side` is `top` or `bottom`, `dnp` is `yes` or empty. Text cells are guarded (1.2) and quoted when they hold `,`, `;`, `"`, CR or LF.

The import applies `import_unit` and `import_bottom_mirror_width_mm` and leaves the angle as the file has it. `bottom_rotation` is applied once, when the table is read. (Informative: PHOENIX-PNP before 0.2.7 applied it at both steps; a table imported by such a version with a rule other than `keep` has to be imported again.)

### 2.4 Examples

```csv
ref,val,package,x,y,rot,side,dnp
R1,10k,R_0603,12.5,8,90,top,
C3,100nF,C_0402,20,8.25,0,bottom,yes
```

```text
## Unit = mm
# Ref  Val   Package   PosX     PosY    Rot  Side
R1     10k   R_0603    12.5000  8.0000  90   top
U1     "LM 358"  SOIC-8  30.0   12.0    180  bottom
```

## 3. Bill of materials: `bom/<name>`

CSV (1.2). The header is the first non-empty row. There are no comments and no preamble. At most `max_parts` data rows.

Names are matched exactly after trimming, without regard to case (`_` is not a space). Unknown columns are ignored; for each column below the first matching header cell is used. Missing cells are empty.

| Column | Accepted names | Required | Value |
| --- | --- | --- | --- |
| references | `designator`, `designators`, `reference`, `references`, `refdes`, `ref`, `parts`, `part`, `refs` | yes, non-empty in every row | list of references |
| value | `value`, `val`, `comment`, `description`, `name` | no | text |
| package | `footprint`, `package`, `pattern`, `case`, `package/footprint` | no | text |
| quantity | `quantity`, `qty`, `count`, `quantidade` | no | whole number, 0 or more, or empty |
| part number | `part number`, `mpn`, `manufacturer part`, `lcsc part #`, `lcsc`, `supplier part` | no | text |

The `header_*` keys of the configuration do not apply to a BOM.

**References** are separated by commas, semicolons or white space (quote the cell when it holds the delimiter). A range is `R1-R5` or `R1-5`: same letters, ascending; leading zeros keep their width (`R08-R10`); spaces around the dash and en or em dashes are accepted. A dashed item whose ends are not both numbered (`TP-A`) is one reference. The ranges of one cell stand for at most 10 000 references, and a range number is at most 1 000 000.

A quantity that differs from the number of references, and a reference listed twice, are not reading errors; the BOM check reports them.

```csv
Designator,Value,Footprint,Qty,MPN
"R1-R3, R7",10k,R_0603,4,RC0603FR-0710KL
C1,100nF,C_0402,1,
```

## 4. Feeders: `feeders/<name>`

CSV (1.2). The header is the first row. There are no comments. Column names are matched without regard to case, in any order. **An unknown column, a column written twice or a missing required column is an error.** Every data row MUST have exactly as many cells as the header. At most 10 000 feeders; a table with a header only is valid.

| Column | Required | Value | Default |
| --- | --- | --- | --- |
| `id` | yes | text, non-empty, unique (case included) | - |
| `value` | yes | text | - |
| `package` | yes | text | - |
| `x`, `y` | yes | length of the pick place, mm unless the cell has a unit; within 10 000 mm | - |
| `count` | yes | whole number 0 to 1 000 000; for a tray not above the cells that are used (`cols` times `rows`, less those of `skip`) | - |
| `priority` | no | `low`, `normal`, `high` | `normal` |
| `kind` | no | `tape`, `tube`, `bulk`, `tray`, `strip` | `tape` |
| `cols`, `rows` | tray | whole number 1 to 1000 | - |
| `pitch_x`, `pitch_y` | tray | mm, -1000 to 1000, not 0 | - |
| `pitch` | strip | mm, -1000 to 1000, not 0 | - |
| `rotation` | no | degrees, -3600 to 3600, reduced to 0 up to 360; angle of the parts (tape, tube, bulk) or of the axes (tray, strip) | 0 |
| `enabled` | no | `yes`, `true`, `1`, `no`, `false`, `0` | yes |
| `warn_below` | no | number 0 to 1 000 000, fraction dropped; 0 is no warning | 0 |
| `slot` | no | text | none |
| `fill` | no | `rows`, `columns`, `snake` | `tray_fill` |
| `skip` | no | tray only: cells that hold no part, as `column:row` counted from 1, separated by spaces or `;`, each once and inside the tray | none |

Words are matched without regard to case. An empty cell takes the default. `cols`, `rows`, `pitch_x`, `pitch_y` are not checked unless `kind` is `tray`, nor `pitch` unless it is `strip`; `rotation` and `fill` are checked for every kind. Decimal comma is accepted in `x`, `y`, `rotation`, `pitch`, `pitch_x` and `pitch_y`. A bad value refuses the whole table (`PHOENIX-PNP-013`).

A writer SHOULD write the first 18 columns, and MUST write `skip` only when a tray has cells to skip: programs released before that column (up to 0.2.8) refuse a table that has it, instead of picking from an empty cell.

A new column is a change that a reader of today refuses. A later version adds one only when a table that needs it must not be read without it, and with the same rule: it is written only when it is used.

```csv
id,value,package,x,y,count,kind,cols,rows,pitch_x,pitch_y,pitch,rotation
F1,10k,R_0603,10,200,500,tape,,,,,,90
T1,LM358,SOIC-8,50,200,20,tray,5,4,12,10,,0
S1,100nF,C_0402,90,200,30,strip,,,,,4,0
```

## 5. Machine configuration: `settings/machine.cfg`

### 5.1 Syntax

- One `key = value` per line, split at the first `=`. Key and value are trimmed. Keys are matched without regard to case.
- A blank line, or a line whose first character is `#`, is ignored. There are no end-of-line comments and no quoting: a `#` or a quote after the `=` is part of the value.
- A line that is not a comment and has no `=`, or is longer than 4096 characters, is an error.
- Every key is optional. **An unknown key, a key written twice, an invalid value or a value outside its range refuses the whole file.** A file read from a project is the exception for unknown keys only: they are ignored (`../branches/common-rules.md`), even written twice. Only `rotation`, `sim_part_fail`, `sim_feeder_fail`, `actuator`, `head` and `tip_compat` MAY repeat; they add entries, in order.

### 5.2 Secrets

A stored `machine.cfg` MUST NOT set `server_token`, `server_station_key`, `node_head_token` or `node_feeder_token`, which are credentials: a writer refuses a configuration that gives one a value, in a setting or left in a comment. A line with an empty value is accepted. The same holds for any later key that holds a token, a password or a key of access (`../branches/common-rules.md`).

`camera_source` MUST NOT carry a user or password in a stream address.

### 5.3 Cross-checks

After all lines are read, a file is refused unless: `z_min_mm` < `z_max_mm`; `safe_z_mm` is within them and not below `board_top_z_mm`; `limit_x_min_mm` < `limit_x_max_mm` and the same for Y; `nozzle_angle_min_deg` <= `nozzle_angle_max_deg`; `fault_limit` <= `fault_window`; `place_retries` + 1 <= `max_placement_attempts`; `vacuum_free_kpa` <= `vacuum_release_max_kpa` < `vacuum_pick_min_kpa` <= `vacuum_held_kpa`; `tip_changer_x_mm` and `tip_changer_y_mm` are both present or both absent. Omitted keys count with their defaults.

### 5.4 Value types

| Type | Form |
| --- | --- |
| bool | `yes`, `true`, `on`, `1` / `no`, `false`, `off`, `0` (any case) |
| int | whole number |
| num | finite decimal number with a point; no unit suffix |
| enum | one of the listed words (any case) |
| text(n) | up to n characters, no control characters, may be empty |
| list | comma-separated, lower-cased, empty items dropped; at most 50 items of 64 characters; replaces the default, and may be empty |

Units are given by the key suffix: `_mm`, `_s`, `_ms`, `_deg`, `_kpa`, `_percent` and `_pct` (per cent), `_mm_s`, `_mm_s2`, `_mm_s3`, `_deg_s`, `_px`. In the tables, "a to b" is inclusive.

### 5.5 Keys

#### General and file limits

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `schema_version` | int | 1 to 1000000; above 1 is refused | 1 |
| `language` | enum | `en`, `es`, `de`, `fr`, `it`, `ja`, `zh`, `pt` | `en` |
| `max_file_bytes` | int | 1024 to 1073741824 | 16777216 |
| `max_parts` | int | 1 to 50000 | 50000 |
| `read_max_ms` | int | 100 to 600000 | 10000 |
| `undo_limit` | int | 1 to 1000 | 100 |
| `journal_steps` | int | 0 to 1000000; 0 runs to the end | 0 |
| `simulate_runs_count` | int | 1 to 10000 | 20 |
| `busy_gaps_listed` | int | 1 to 1000 | 5 |
| `recipe_max_bytes` | int | 256 to 1048576 | 65536 |
| `recipe_max_rules` | int | 1 to 1000 | 64 |

#### Motion, timing and nozzles

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `nozzles` | int | 1 to 6 | 1 |
| `speed_mm_s` | num | 1 to 5000; sets both X and Y speed, a later line wins | - |
| `x_speed_mm_s` | num | 1 to 5000 | 150 |
| `y_speed_mm_s` | num | 1 to 5000 | 150 |
| `x_accel_mm_s2` | num | 1 to 100000 | 2000 |
| `y_accel_mm_s2` | num | 1 to 100000 | 2000 |
| `x_jerk_mm_s3` | num | 0 to 10000000 | 0 |
| `y_jerk_mm_s3` | num | 0 to 10000000 | 0 |
| `pick_s` | num | 0 to 60 | 0.4 |
| `place_s` | num | 0 to 60 | 0.4 |
| `feed_s` | num | 0 to 60 | 0.2 |
| `tip_change_s` | num | 0 to 600 | 3 |
| `rotation_deg_s` | num | 1 to 100000 | 720 |
| `nozzle_angle_min_deg` | num | -720 to 0 | -360 |
| `nozzle_angle_max_deg` | num | 0 to 720 | 360 |
| `pre_rotate` | bool | | yes |
| `nozzle_runout_mm` | num | 0 to 5 | 0 |
| `nozzle_runout_deg` | num | -180 to 180 | 0 |
| `nozzle_life_warn` | int | 0 to 1000000000; 0 no warning | 500000 |
| `nozzle_z_tol_mm` | num | 0.001 to 1 | 0.02 |
| `backlash_x_mm` | num | 0 to 2 | 0 |
| `backlash_y_mm` | num | 0 to 2 | 0 |
| `backlash_mode` | enum | `off`, `approach` | `off` |
| `jog_steps_mm` | text | 1 to 8 numbers from 0.001 to 50, comma-separated, strictly ascending | `0.1,1,10` |

#### Z, limits and tip changer

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `safe_z_mm` | num | -1000 to 1000 | 5 |
| `board_top_z_mm` | num | -1000 to 1000 | 0 |
| `z_min_mm` | num | -1000 to 1000 | -10 |
| `z_max_mm` | num | -1000 to 1000 | 50 |
| `limit_x_min_mm` | num | -100000 to 100000 | -2000 |
| `limit_x_max_mm` | num | -100000 to 100000 | 2000 |
| `limit_y_min_mm` | num | -100000 to 100000 | -2000 |
| `limit_y_max_mm` | num | -100000 to 100000 | 2000 |
| `board_thickness_mm` | num | 0.1 to 20 | 1.6 |
| `z_clearance_mm` | num | 0 to 50 | 1 |
| `z_check_uses_positions` | bool | | no |
| `driver_moving_feeders` | bool | the job may take parts from strips and trays | no |
| `z_place_per_part` | bool | | no |
| `feeder_top_z_mm` | num | 0 to 100 | 0 |
| `z_contact_tolerance_mm` | num | 0 to 5 | 0.5 |
| `tip_changer_x_mm` | num | -100000 to 100000 | unset |
| `tip_changer_y_mm` | num | -100000 to 100000 | unset |

#### Faults, retries and planning

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `feed_retries` | int | 0 to 10 | 1 |
| `pick_retries` | int | 0 to 10 | 2 |
| `place_retries` | int | 0 to 10 | 1 |
| `max_placement_attempts` | int | 1 to 20 | 3 |
| `error_policy` | enum | `alert`, `defer` | `alert` |
| `fault_window` | int | 1 to 100 | 6 |
| `fault_limit` | int | 0 to 100 | 3 |
| `fault_action` | enum | `disable`, `alert` | `disable` |
| `order` | enum | `nearest`, `part`, `height_part`, `pick`, `tips`, `none` | `nearest` |
| `placement_order` | text | up to 6 distinct of `unit`, `feeder`, `part`, `height`, `area`, `quantity`, each with optional `:asc` or `:desc`; empty leaves `order` in charge | empty |
| `tip_strategy` | enum | `minimize`, `as_planned`, `optimize` | `minimize` |
| `two_opt` | bool | | yes |
| `two_opt_max_points` | int | 3 to 20000 | 2000 |
| `two_opt_passes` | int | 1 to 100 | 10 |
| `or_opt` | bool | | no |
| `rank_step` | int | 1 to 1000 | 10 |
| `tip_opt_max_evals` | int | 1 to 1000000 | 20000 |
| `tip_opt_time_limit_s` | num | 0.01 to 60 | 1 |

#### Part defaults and rules

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `component_origin` | enum | `cad_origin`, `pads_center` | `cad_origin` |
| `default_height_mm` | num | 0 to 100 | 1 |
| `default_through_board_mm` | num | 0 to 20 | 0 |
| `default_bin` | int | 0 to 4 | 0 |
| `default_tip` | text(64) | | empty |
| `default_rank` | int | -1000 to 1000 | 0 |
| `default_tape_mm` | num | 1 to 100 | 8 |
| `rotation` | rule, repeats | `PATTERN : DEGREES` | none |
| `tip_compat` | rule, repeats | `PATTERN : TIP, TIP, ...` | none |
| `tip_compat_mode` | enum | `fewest_changes`, `preferred` | `fewest_changes` |

In a pattern `*` is any run of characters and `?` one character, without regard to case; the first rule that matches the package applies.

- `rotation`: split at the last `:`; pattern 1 to 128 characters; degrees -360 to 360; at most 1000 rules.
- `tip_compat`: split at the last `:`; pattern 1 to 128 characters, not repeated; 1 to 8 different tips of at most 64 characters; at most 64 rules.

#### Table reading and import

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `header_reference` | list | more column names | empty |
| `header_value` | list | more column names | empty |
| `header_package` | list | more column names | empty |
| `header_x` | list | more column names | empty |
| `header_y` | list | more column names | empty |
| `header_rotation` | list | more column names | empty |
| `header_side` | list | more column names | empty |
| `header_dnp` | list | more column names | empty |
| `header_fitted` | list | more column names | empty |
| `dnp_yes_words` | list | more words meaning yes | empty |
| `dnp_no_words` | list | more words meaning no | empty |
| `position` | enum | `any`, `center`, `origin` | `any` |
| `bottom_rotation` | enum | `keep`, `mirror`, `half_turn` | `keep` |
| `import_unit` | enum | `mm`, `mil`, `mils`, `inch`, `in`, `inches` | `mm` |
| `import_bottom_mirror_width_mm` | num | 0 to 10000; 0 off | 0 |
| `tray_fill` | enum | `rows`, `columns`, `snake` | `rows` |

#### Simulation

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `sim_seed` | int | 0 to 9223372036854775807 | 1 |
| `sim_feed_fail_rate` | num | 0 to 1 | 0 |
| `sim_pick_fail_rate` | num | 0 to 1 | 0 |
| `sim_place_fail_rate` | num | 0 to 1 | 0 |
| `sim_part_fail` | rule, repeats | `PATTERN : PICK : PLACE`; pattern 1 to 128 characters; chances 0 to 1; at most 1000 | none |
| `sim_feeder_fail` | rule, repeats | `FEEDER : PICK`; id 1 to 64 characters; chance 0 to 1; at most 1000 | none |
| `sim_camera_fail_rate` | num | 0 to 1 | 0 |
| `sim_align_dx_mm` | num | -50 to 50 | 0 |
| `sim_align_dy_mm` | num | -50 to 50 | 0 |
| `sim_align_deg` | num | -180 to 180 | 0 |
| `sim_align_noise_mm` | num | 0 to 10 | 0 |
| `sim_vacuum_noise_kpa` | num | 0 to 50 | 0 |
| `sim_vacuum_miss_rate` | num | 0 to 1 | 0 |
| `sim_vacuum_stuck_rate` | num | 0 to 1 | 0 |

#### Window

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `gui_steps_per_s` | num | 0.1 to 1000 | 4 |
| `gui_theme` | enum | `phoenix`, `light`, `contrast` | `phoenix` |
| `gui_part_size_mm` | num | 0.2 to 50 | 2 |

#### Heads, actuators and vacuum

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `head` | rule, repeats | see below | one head with `nozzles` nozzles |
| `actuator` | rule, repeats | `NAME : DELAY_S`; delay 0 to 10; at most 32 | none |
| `vacuum` | bool | | no |
| `vacuum_suck_s` | num | 0 to 10 | 0.08 |
| `vacuum_blow_s` | num | 0 to 10 | 0.05 |
| `vacuum_free_kpa` | num | 0 to 101 | 8 |
| `vacuum_held_kpa` | num | 0 to 101 | 62 |
| `vacuum_pick_min_kpa` | num | 0 to 101 | 40 |
| `vacuum_release_max_kpa` | num | 0 to 101 | 20 |
| `vacuum_margin_pct` | num | 0 to 45 | 25 |
| `vacuum_min_gap_kpa` | num | 0 to 100 | 10 |
| `vacuum_min_readings` | int | 1 to 1000 | 5 |

Names of heads and actuators are 1 to 32 ASCII letters, digits, `_` or `-`, each used once.

`head` is `NAME : NOZZLES : OFFSET_X : OFFSET_Y : CAMERA_X : CAMERA_Y : CAMERA_ROT : CAMERA_UNITS : CAMERA_LENS`, at most 4. `NAME` and `NOZZLES` (1 to 6) are required; the rest MAY be left out or empty. Offsets -2000 to 2000 mm (default 0); camera X and Y -500 to 500 mm; rotation -180 to 180; units per pixel 0 or 0.001 to 10; lens scale 0.5 to 2. An omitted camera field takes the `camera_*` value.

#### Camera, vision and alignment

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `camera_source` | text | `simulator` or `sim`; `system:N` (0 to 63); `stream:URL` (`http`, `https`, `rtsp`, `rtsps`; at most 256 characters, no spaces) | `simulator` |
| `camera_units_per_px` | num | 0 or 0.001 to 10 | 0 |
| `camera_offset_x_mm` | num | -500 to 500 | 0 |
| `camera_offset_y_mm` | num | -500 to 500 | 0 |
| `camera_rotation_deg` | num | -180 to 180 | 0 |
| `camera_flip_x` | bool | | no |
| `camera_flip_y` | bool | | no |
| `camera_lens_scale` | num | 0.5 to 2 | 1 |
| `camera_lens_k1` | num | -0.01 to 0.01 | 0 |
| `camera_correct_lens` | bool | | no |
| `camera_settle_ms` | int | 0 to 10000 | 150 |
| `camera_light_warmup_ms` | int | 0 to 10000 | 50 |
| `camera_light_stays_on` | bool | | yes |
| `camera_pattern_pitch_mm` | num | 0.01 to 100 | 1 |
| `camera_pattern_max_residual_mm` | num | 0.0001 to 5 | 0.05 |
| `camera_combined` | bool | | no |
| `camera_combined_touch` | bool | | no |
| `camera_pattern_origin_x_mm` | num | -10000 to 10000 | 0 |
| `camera_pattern_origin_y_mm` | num | -10000 to 10000 | 0 |
| `shot_overlap_pct` | num | 0 to 90 | 20 |
| `shot_max` | int | 1 to 400 | 9 |
| `vision` | enum | `off`, `pipeline` | `off` |
| `align` | bool | | no |
| `pick_tolerance_mm` | num | 0.001 to 50 | 0.5 |
| `align_passes` | int | 1 to 5 | 1 |
| `align_settle_s` | num | 0 to 10 | 0.1 |
| `align_rereads` | int | 0 to 5 | 0 |
| `lml_max_step_mm` | num | 0.01 to 20 | 0.5 |
| `lml_tolerance_mm` | num | 0.001 to 5 | 0.02 |
| `lml_max_iterations` | int | 1 to 20 | 4 |
| `lml_gain` | num | 0.05 to 1 | 0.8 |
| `lml_offset_x_mm` | num | -50 to 50 | 0 |
| `lml_offset_y_mm` | num | -50 to 50 | 0 |
| `part_size_tol_mm` | num | 0.01 to 5 | 0.3 |
| `part_angle_tol_deg` | num | 0.1 to 45 | 5 |
| `part_offset_max_mm` | num | 0.1 to 20 | 2 |
| `place_learn` | bool | | no |
| `place_learn_apply` | bool | | no |
| `place_learn_cap_mm` | num | 0.01 to 1 | 0.3 |
| `place_learn_outlier` | num | 1.5 to 10 | 3.5 |
| `place_learn_min` | int | 1 to 1000 | 3 |
| `place_learn_memory` | int | 1 to 100000 | 100 |

#### Fiducials and panels

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `fiducial_mode` | enum | `auto`, `similarity`, `affine` | `auto` |
| `fiducial_max_residual_mm` | num | 0.001 to 100 | 0.5 |
| `fiducial_words` | list | words in value or package that mark a fiducial | `fiducial` |
| `fiducial_refs` | list | reference prefixes before a number | `fid,fd` |
| `fiducial_check` | enum | `off`, `warn`, `refuse` | `warn` |
| `fiducial_max_rotation_deg` | num | 0.1 to 180 | 5 |
| `fiducial_scale_tol_percent` | num | 0.01 to 50 | 1 |
| `fiducial_shear_tol_deg` | num | 0.01 to 45 | 0.5 |
| `fiducial_max_shift_mm` | num | 0.1 to 1000 | 5 |
| `fiducial_level_turn_deg` | num | 0.1 to 180 | 2 |
| `fiducial_reject` | enum | `refuse`, `drop_worst` | `refuse` |
| `local_fid_apply` | bool | | no |
| `local_fid_max_shift_mm` | num | 0.01 to 10 | 0.5 |
| `local_fid_max_turn_deg` | num | 0.1 to 45 | 2 |
| `panel_cols` | int | 1 to 100 | 2 |
| `panel_rows` | int | 1 to 100 | 2 |
| `panel_pitch_x_mm` | num | 0.001 to 10000 | 50 |
| `panel_pitch_y_mm` | num | 0.001 to 10000 | 50 |
| `panel_fiducial_mm` | num | 0 to 1000; 0 none | 0 |
| `panel_board_width_mm` | num | 0 to 10000; 0 is the pitch | 0 |
| `panel_board_height_mm` | num | 0 to 10000; 0 is the pitch | 0 |
| `panel_fid_min_sep_mm` | num | 0 to 1000 | 10 |
| `panel_clearance_mm` | num | 0 to 50 | 1 |

#### Feeders, tapes and slots

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `feeder_fail_percent` | num | 0 to 100 | 20 |
| `feeder_fail_min_picks` | int | 1 to 100000 | 10 |
| `feeder_pitch_step_mm` | num | 0 to 100; 0 no check | 2 |
| `feeder_min_gap_mm` | num | 0 to 1000; 0 no check | 3 |
| `feeder_slots_max_plans` | int | 1 to 1000000 | 5000 |
| `tape_pitch_tol_mm` | num | 0 to 2 | 0.05 |
| `slot_pitch_mm` | num | 0.5 to 50 | 4 |
| `slot_gap_mm` | num | 0 to 50 | 4 |
| `slot_bank_slots` | int | 1 to 256 | 60 |
| `slot_reach_mm` | num | 1 to 5000 | 240 |
| `drag_hole_pitch_mm` | num | 1 to 16 | 4 |
| `drag_max_picks_per_stroke` | int | 1 to 16 | 4 |
| `reel_change_s` | num | 0 to 3600 | 60 |
| `lot_max_weeks` | int | 1 to 1040 | 104 |

#### Polarity, orders and production

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `polarity_refs` | list | patterns of references | `d*,led*,u*,ic*,q*,cp*,j*` |
| `polarity_packages` | list | patterns of packages | `*led*,*dip*,*soic*,*sop*,*qfn*,*qfp*,*bga*,*sot*,*sod*,*dfn*,*tant*,cp_*,*elec*` |
| `polarity_without_rotation` | enum | `warn`, `fail` | `warn` |
| `order_spare_percent` | num | 0 to 100 | 0 |
| `order_spare_min` | int | 0 to 1000 | 0 |
| `order_boards` | int | 1 to 100000 | 1 |
| `shift_minutes` | int | 30 to 1440 | 480 |
| `parts_diff_tol_mm` | num | 0 to 100 | 0.01 |
| `parts_diff_rot_tol_deg` | num | 0 to 180 | 0.5 |
| `board_stats_near_mm` | num | 0 (off) or 0.01 to 50 | 0 |
| `board_stats_limit` | int | 1 to 1000 | 20 |
| `clearance_min_mm` | num | 0 to 5 | 0.2 |
| `testboard_pitch_mm` | num | 0.2 to 100 | 2 |
| `testboard_count` | int | 1 to 5000 | 40 |

#### Files for assembly and footprints

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `fab_dnp_mode` | enum | `column`, `omit` | `column` |
| `fab_dnp_column` | text(64) | | `Customer Supply` |
| `fab_tht_words` | list | words in a package name | `tht,dip,axial,radial,pinheader,pinsocket,through,to-220,to-92,to-247,hole` |
| `cpl_origin_x_mm` | num | -10000 to 10000 | 0 |
| `cpl_origin_y_mm` | num | -10000 to 10000 | 0 |
| `cpl_flip_y` | bool | | no |
| `cpl_rotation_cw` | bool | | no |
| `cpl_rotation_offset_deg` | num | -360 to 360 | 0 |
| `cpl_bottom_rotation` | enum | `keep`, `mirror`, `half_turn` | `keep` |
| `ipc_density` | enum | `L`/`least`/`c`, `N`/`nominal`/`b`, `M`/`most`/`a` | `N` |
| `ipc_search_limit` | int | 1 to 1000 | 20 |
| `ipc_search_distance` | int | 0 to 8 | 2 |

#### Manufacturability (`dfm_`) and stencil (`stencil_`)

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `dfm_verified` | bool | | no |
| `dfm_pad_pitch_mm` | num | 0.05 to 20 | 1.27 |
| `dfm_pad_gap_min_mm` | num | 0 to 5 | 0.2 |
| `dfm_smt_gap_mm` | num | 0 to 20 | 1 |
| `dfm_track_center_frac` | num | 0 to 1 | 0.25 |
| `dfm_tooling_edge_mm` | num | 0 to 50 | 3 |
| `dfm_smt_tooling_edge_mm` | num | 0 to 50 | 5 |
| `dfm_tooling_hole_mm` | num | 0.1 to 10 | 2 |
| `dfm_hole_tol_mm` | num | 0 to 2 | 0.1 |
| `dfm_fid_diameter_mm` | num | 0.1 to 5 | 1 |
| `dfm_fid_edge_mm` | num | 0 to 50 | 3.85 |
| `dfm_fid_ring_mm` | num | 0 to 20 | 2 |
| `dfm_rail_min_mm` | num | 0 to 50 | 4 |
| `stencil_thickness_mm` | num | 0.03 to 0.5 | 0.12 |
| `stencil_thickness_min_mm` | num | 0.03 to 0.5 | 0.10 |
| `stencil_thickness_max_mm` | num | 0.03 to 0.5 | 0.15 |
| `stencil_reduction_percent` | num | 0 to 50 | 6 |
| `stencil_reduction_min_percent` | num | 0 to 50 | 5 |
| `stencil_reduction_max_percent` | num | 0 to 50 | 7 |
| `stencil_fine_reduction_percent` | num | 0 to 50 | 15 |
| `stencil_fine_reduction_min_percent` | num | 0 to 50 | 10 |
| `stencil_fine_reduction_max_percent` | num | 0 to 50 | 20 |
| `stencil_fine_pitch_mm` | num | 0.1 to 5 | 0.5 |
| `stencil_area_ratio_min` | num | 0.1 to 3 | 0.66 |
| `stencil_thermal_percent` | num | 1 to 100 | 60 |
| `stencil_thermal_min_percent` | num | 1 to 100 | 50 |
| `stencil_thermal_max_percent` | num | 1 to 100 | 75 |
| `stencil_thermal_side_mm` | num | 0.5 to 50 | 2 |
| `stencil_window_max_mm` | num | 0.3 to 20 | 2 |
| `stencil_web_mm` | num | 0.05 to 5 | 0.3 |

#### Paste dispenser, nodes and status light

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `paste_dispenser` | bool | | no |
| `paste_dispenser_pressure_kpa` | num | 1 to 1000 | 100 |
| `paste_dispenser_time_ms` | num | 1 to 60000 | 100 |
| `paste_dispenser_ms_per_mm2` | num | 0 to 10000 | 0 |
| `node_silence_limit` | int | 1 to 100 | 3 |
| `node_timeout_s` | num | 0.1 to 120 | 0.5 |
| `node_order_timeout_s` | num | 0.5 to 120 | 2 |
| `node_orders` | bool | an order that moves something may be sent to a node | no |
| `node_head_address`, `node_feeder_address` | text(255) | `host:port`; empty is no node | empty |
| `node_head_token`, `node_feeder_token` | text(1024) | secret; see 5.2 | empty |
| `tower_idle_gap_s` | num | 0 to 3600 | 2 |
| `tower_slow_factor` | num | 1 to 100 | 3 |

#### Queue and hooks

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `queue_confirm` | bool | | yes |
| `queue_stop_on_failure` | bool | | yes |
| `queue_relative_paths` | bool | | no |
| `queue_gui_ask_run` | bool | | yes |
| `hooks` | bool | | no |
| `hooks_timeout_s` | num | 1 to 60 | 5 |
| `hooks_max_runs` | int | 1 to 100 | 20 |

#### Server

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `mode` | enum | `local`, `server` | `local` |
| `server_address` | text(255) | host and port, or URL | empty |
| `server_token` | text(1024) | secret; see 5.2 | empty |
| `server_machine` | text | empty, or 1 to 64 ASCII letters, digits, `_`, `-` | empty |
| `server_timeout_s` | num | 0.5 to 120 | 5 |
| `server_poll_ms` | int | 50 to 60000 | 500 |
| `server_attempts` | int | 1 to 10; old name, see below | 3 |
| `server_retries` | int | 0 to 5 | 2 |
| `server_mdns` | bool | | no |
| `server_station_key` | text(200) | secret; empty, or starts with `eh3dst_` and has no space | empty |
| `server_plain_any_host` | bool | | no |
| `server_tls_pin` | text | up to 4 SHA-256 fingerprints of 64 hexadecimal digits, comma-separated | empty |
| `server_tls_pinning` | bool | | yes |
| `server_token_keychain` | bool | | yes |
| `server_window_authorize` | bool | | no |

When `server_attempts` is present and `server_retries` is not, the retries are attempts minus 1, at most 5.

#### Board height, drag feeding and machine sheet

| Key | Type | Range or values | Default |
| --- | --- | --- | --- |
| `heightmap_max_warp_mm` | num | 0.05 to 20 | 1 |
| `plan_height_map` | text(260) | path of a height table (`x_mm,y_mm,z_mm`); empty is a flat board | empty |
| `plan_height_zero` | text(40) | `x,y` in mm; empty is the lowest corner | empty |
| `plan_drag_positions` | bool | | no |
| `spec_table` | text(80) | | empty |
| `spec_machine` | text(80) | | empty |
| `spec_work_area` | text(80) | | empty |
| `spec_smallest_part` | text(80) | | empty |
| `spec_max_speed_mm_s` | num | 0 to 100000; 0 not measured | 0 |

### 5.6 Example

```text
# pick and place settings
schema_version = 1
nozzles = 2
speed_mm_s = 200
bottom_rotation = keep
header_x = posición x
rotation = SOT-23* : 180
head = main : 2
tip_compat = *0402* : 503, 504
```

## 6. Reading a stored project

Opening the branch parses `machine.cfg` first, when present, and reads the three tables with it (`header_*`, `bottom_rotation`, `tray_fill`, limits); otherwise the reader's own configuration is used. Saving checks the tables with the configuration of the program that saves, not with the one being saved, so a writer SHOULD check that the stored tables read with the stored configuration.

A table stored **without** `machine.cfg` is read with the configuration of the reader, and two programs can then understand other columns or angles. A writer that uses names of columns or a `bottom_rotation` other than the defaults MUST store `machine.cfg` too.

Some keys belong to the computer of the person and not to the project: `camera_source`, `plan_height_map`, `queue_*`, `hooks*`, `node_*`, `mode` and `server_*`. A writer SHOULD leave them out, and a reader SHOULD take them from the configuration of the person and not from the project. A project MUST NOT turn on `hooks` or `node_orders` by being opened.
