# Text formats of branch `laser`, format 1.0

`settings/laser.cfg` (settings), `settings/materials.cfg` (library of materials) and `settings/objects.cfg` (settings of single objects). See `../branches/laser.md`.

## 1. Common rules

| Rule | Behaviour |
| --- | --- |
| Encoding | UTF-8 without NUL bytes. A writer MUST write UTF-8. A UTF-8 byte order mark is accepted. A program reading a file from disk refuses UTF-16, NUL bytes and invalid UTF-8; reading from a project replaces invalid bytes with U+FFFD. |
| Line ends | LF or CR LF. |
| Line | `[section]` or `key = value`. Spaces around the line, the key and the value are removed. The first `=` separates key and value. |
| Comments | Only whole lines whose first non-blank character is `#` or `;`. There is no comment after a value or a section: it becomes part of it. |
| Blank lines | Ignored. |
| Errors | An unknown section, an unknown key, a setting outside every section, a line that is neither form, or a value of the wrong type or out of range refuses the whole file. Nothing is clipped unless stated. In a file read from a project an unknown key of a known section is ignored instead, and since 1.2 an unknown section too (`../branches/common-rules.md`). |

A switch is `on`, `true`, `yes` or `1`, or `off`, `false`, `no` or `0`, in any case. `num` is a finite decimal number; `int` is a whole number of 0 or more without a decimal point. Words of a list of choices are accepted in any case.

### Sizes

A writer of the suite puts a settings file of at most 4 MiB in a project. The loaders of the same files from disk are stricter: `laser.cfg` 1 MiB, `materials.cfg` 1 MiB, `objects.cfg` 256 KiB. A writer SHOULD keep within the lower figures. A reader SHOULD apply the lower figures to a file taken from a project too.

The files are stored byte for byte as they were given. A writer of the suite parses each one first and refuses the save if it does not parse.

## 2. settings/laser.cfg

### 2.1 Secrets

`server_token` and `server_station_key` are credentials and MUST NOT be stored with a value. A writer refuses a file that gives one (keys compared without regard to case).

### 2.2 Syntax

* Keys are case sensitive. Section words are not; section names (after the word) are compared in lower case.
* A key given more than once takes its last value. A section given more than once is merged.
* A line `key.<entry> = <shortcut>` (or `none`) gives a key of the keyboard to an entry of the menus; at most 200. It belongs to the person: a reader ignores it in a project. Programs released before it (up to 0.2.8) refuse one that stands before the first section.
* Two kinds of line are allowed anywhere, even outside sections:
  * a key that starts with `dock.` (arrangement of the window): ignored, any value;
  * a key that starts with `attachments.` or `viewer.`: a limit of the attachments panel, int from 1 to 4096 (MiB). The keys are `attachments.max_mb`, `viewer.max_attachment_mb`, `viewer.max_pdf_mb`, `viewer.max_image_mb`, `viewer.max_text_mb`, `viewer.max_office_mb` and `viewer.max_preview_mb`. Any other key with these prefixes is an error.
* Sections without a name: `limits`, `read`, `order`, `offset`, `hatch`, `machine`, `frame`, `focus`, `trace`, `tone`, `raster`, `verify`, `paths`, `calibrate`, `text`, `qr`, `barcode`, `marks`, `server`, `send`, `journal`, `grbl`, `interlocks`, `job`, `live`, `defaults`; and, only in the file of the person, `macros`, `presets` and `camera` (2.10).
* Named sections: `[layer NAME]`, `[sublayer LAYER/LABEL]`, `[profile NAME]`, `[zone NAME]`.

Every section and key is optional. In the tables, a range includes both ends.

### 2.3 Reading the drawing

| Section | Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- | --- |
| `limits` | `max_file_bytes` | int, bytes | 1 to 1073741824 | 33554432 |
| `limits` | `max_depth` | int | 1 to 1000 | 64 |
| `limits` | `max_nodes` | int | 1 to 50000000 | 200000 |
| `limits` | `max_shapes` | int | 1 to 10000000 | 100000 |
| `limits` | `max_points` | int | 1 to 100000000 | 2000000 |
| `limits` | `max_curve_segments` | int | 1 to 100000 | 2000 |
| `limits` | `max_coordinate_mm` | num, mm | above 0, to 10000000 | 100000 |
| `limits` | `max_bitmaps` | int | 1 to 1000 | 16 |
| `limits` | `max_bitmap_bytes` | int, bytes | 1 to 1073741824 | 16777216 |
| `limits` | `max_bitmap_pixels` | int | 1 to 400000000 | 20000000 |
| `limits` | `max_csv_bytes` | int, bytes | 1 to 1073741824 | 1048576 |
| `limits` | `max_csv_rows` | int | 1 to 1000000 | 10000 |
| `limits` | `max_csv_columns` | int | 1 to 1000 | 64 |
| `limits` | `max_ms` | int, ms | 100 to 600000 | 10000 |
| `read` | `dpi` | num, pixels per inch | 1 to 2400 | 96 |
| `read` | `tolerance_mm` | num, mm | 0.001 to 1 | 0.01 |
| `read` | `dxf_unit_mm` | num, mm | 0.001 to 10000 | 1 |
| `read` | `lbrn2_flip_y` | switch | | `on` |
| `read` | `dxf_hatch_fill` | switch | | `off` |
| `read` | `group_by` | word | `auto`, `layer`, `color` (or `colour`) | `auto` |
| `read` | `align` | word | `bbox`, `page` | `bbox` |
| `order` | `join_tolerance_mm` | num, mm | 0 to 1 | 0.01 |
| `order` | `join_max_paths` | int | 1 to 1000000 | 5000 |
| `order` | `order_max_items` | int | 1 to 1000000 | 20000 |
| `order` | `containment_max_items` | int | 1 to 100000 | 1500 |
| `order` | `two_opt` | switch | | `on` |
| `order` | `merge_doubled` | switch | | `off` |
| `order` | `two_opt_max_items` | int | 1 to 100000 | 2000 |
| `order` | `two_opt_budget` | int | 0 to 10000000000 | 20000000 |
| `offset` | `max_points` | int | 1 to 1000000 | 5000 |
| `hatch` | `max_lines` | int | 1 to 10000000 | 100000 |

### 2.4 Machine, profiles and safety

| Section | Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- | --- |
| `machine` | `s_max` | int | 1 to 100000 | 1000 |
| `machine` | `overscan_mm` | num, mm | 0 to 50 | 2 |
| `machine` | `rapid_mm_min` | num, mm/min | 1 to 100000 | 6000 |
| `machine` | `laser_watts` | num, W | 0 to 1000; 0 is unknown | 0 |
| `machine` | `laser_mode` | word | `m4` (dynamic power), `m3` (constant) | `m4` |
| `machine` | `origin_x`, `origin_y` | num, mm | -100000 to 100000 | 0 |
| `machine` | `laser_class` | word | `1`, `1C`, `1M`, `2`, `2M`, `3R`, `3B`, `4`, `none` (not said) | `none` |
| `machine` | `air_command` | word | `none`, `m7`, `m8`: the word that turns on the air assist | `none` |
| `machine` | `preview_theme` | word | `normal`, `goggles_450nm` | `normal` |
| `machine` | `focus_z_mm` | num, mm | -1000 to 1000 | 0 |
| `machine` | `bed_x_mm`, `bed_y_mm` | num, mm | both 1 to 100000, or both 0 or less (unknown) | unknown |
| `machine` | `max_passes` | int | 1 to 1000 | 50 |
| `machine` | `max_power_percent` | num, % | 0.1 to 100 | 100 |
| `machine` | `max_speed_mm_min` | num, mm/min | 1 to 30000 | 30000 |
| `machine` | `profile` | text | name of a `[profile NAME]` of the file | none |
| `send` | `max_power_percent` | num, % | 0.1 to 100 | 40 |
| `interlocks` | `estop` | word | `released`, `pressed` | `released` |
| `interlocks` | `enclosure` | word | `closed`, `open`, `unknown` | `unknown` |
| `interlocks` | `air_assist` | word | `on`, `off`, `unknown` | `unknown` |
| `interlocks` | `cooling` | word | `on`, `off`, `unknown` | `unknown` |
| `interlocks` | `first_run` | word | `done`, `pending` | `pending` |
| `interlocks` | `require_enclosure`, `require_air_assist`, `require_cooling`, `require_first_run` | switch | | `off` |
| `verify` | `overscan_mm` | num, mm | 0 to 100 | 0 |
| `verify` | `arc_tolerance_mm` | num, mm | 0.0005 to 1 | 0.01 |
| `verify` | `s_max_mismatch_warns` | switch | | `off` |
| `paths` | `allowed` | list of folders separated by `;` | at most 32, each at most 260 characters; empty entries dropped | none |
| `grbl` | `serial` | switch | | `off` |
| `grbl` | `serial_baud` | int | 9600, 19200, 38400, 57600, 115200, 230400, 250000, 460800, 921600 | 115200 |
| `grbl` | `serial_settle_ms` | int, ms | 0 to 10000 | 2000 |
| `journal` | `auto` | switch | `on` needs `file` | `off` |
| `journal` | `file` | text | no control character; `none` or empty is no journal | none |
| `job` | `anchor` | word | `bottom_left`, `bottom`, `bottom_right`, `left`, `center`, `right`, `top_left`, `top`, `top_right` (hyphen or space may replace `_`) | `bottom_left` |
| `job` | `accel_mm_s2` | num, mm/s2 | 1 to 100000 | 1000 |
| `live` | `power_min_percent`, `speed_min_percent` | num, % | 1 to 200, not above the maximum | 10 |
| `live` | `power_max_percent`, `speed_max_percent` | num, % | 1 to 200 | 100 |

`[profile NAME]` (at most 64, name 1 to 80 characters). A section without keys still defines the profile. An absent key leaves the value of `[machine]`.

| Key | Type, unit | Allowed |
| --- | --- | --- |
| `travel_x_mm`, `travel_y_mm` | num, mm | 1 to 100000; both or neither |
| `max_power_percent` | num, % | 0.1 to 100 |
| `max_speed_mm_min` | num, mm/min | 1 to 30000 |
| `s_max` | int | 1 to 100000 |
| `laser_watts` | num, W | 0 to 1000 |
| `laser_mode` | word | `m4`, `m3` |
| `laser_class` | word | as in `[machine]` |

The profile chosen by `profile` is applied over `[machine]`, wherever the two appear in the file.

`[zone NAME]` (a rectangle to keep out of; at most 64; name 1 to 80 characters).

| Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- |
| `x_mm`, `y_mm` | num, mm | -100000 to 100000 | 0 |
| `width_mm`, `height_mm` | num, mm | above 0, to 100000 | required |
| `margin_mm` | num, mm | 0 to 100 | 0 |
| `kind` | word | `no_burn`, `no_go` (hyphen or space may replace `_`) | `no_go` |

### 2.5 Tools

| Section | Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- | --- |
| `frame` | `feed_mm_min` | num, mm/min | 1 to 30000 | 3000 |
| `frame` | `laps` | int | 1 to 20 | 1 |
| `frame` | `margin_mm` | num, mm | 0 to 100 | 0 |
| `frame` | `pilot_percent` | num, % | 0 to `max_pilot_percent`, and not above the machine power limit | 0 |
| `frame` | `max_pilot_percent` | num, % | 0 to 100 | 5 |
| `focus` | `z_start_mm` | num, mm | -100 to 100 | 0 |
| `focus` | `z_step_mm` | num, mm | -20 to 20; `abs(z_step_mm) * (steps - 1)` at most 50 | 0 |
| `focus` | `steps` | int | 2 to 30 | 9 |
| `focus` | `length_mm` | num, mm | 1 to 100 | 10 |
| `focus` | `spacing_mm` | num, mm | 0.5 to 20 | 2 |
| `focus` | `feed_mm_min` | num, mm/min | 1 to 30000 | 1000 |
| `focus` | `power_percent` | num, % | 0.001 to 100 | 30 |
| `tone` | `brightness`, `contrast` | num | -100 to 100 | 0 |
| `tone` | `gamma` | num | 0.1 to 10 | 1 |
| `tone` | `invert`, `auto_level` | switch | | `off` |
| `raster` | `grayscale`, `one_way` | switch | | `off` |
| `raster` | `min_power_percent` | num, % | 0 to 100 | 0 |
| `raster` | `scan_offset_mm` | num, mm | -2 to 2 | 0 |
| `raster` | `dot_correction_mm` | num, mm | 0 to 2.5 | 0 |
| `trace` | `threshold` | int | 0 to 255 | 128 |
| `trace` | `invert` | switch | | `off` |
| `trace` | `simplify_mm` | num, mm | 0 to 5 | 0.02 |
| `trace` | `min_area_mm2` | num, mm2 | 0 to 1000000 | 0.05 |
| `trace` | `max_pixels` | int | 1 to 25000000 | 4000000 |
| `trace` | `max_contours` | int | 1 to 1000000 | 20000 |
| `trace` | `max_segments` | int | 1 to 50000000 | 2000000 |
| `calibrate` | `steps` | int | 1 to 12 | 5 |
| `calibrate` | `spread_percent` | num, % | 0 to 90 | 40 |
| `calibrate` | `labels` | switch | | `on` |
| `calibrate` | `label_mm` | num, mm | 1 to 20 | 3 |
| `calibrate` | `min_power_percent` | num, % | above 0, to 100 | 1 |
| `calibrate` | `min_feed_mm_min` | num, mm/min | above 0, to 30000 | 10 |
| `text` | `height_mm` | num, mm | 1 to `max_height_mm` | 10 |
| `text` | `max_height_mm` | num, mm | 1 to 1000 | 100 |
| `text` | `spacing_percent` | num, % of height | 0 to 200 | 25 |
| `text` | `line_spacing_percent` | num, % of height | 0 to 300 | 50 |
| `text` | `power_percent` | num, % | above 0, to 100 | 20 |
| `text` | `speed_mm_min` | num, mm/min | 1 to 30000 | 1000 |
| `text` | `passes` | int | 1 to 20 | 1 |
| `text` | `max_chars` | int | 1 to 5000 | 200 |
| `text` | `mirror` | switch | | `off` |
| `text` | `align` | word | `left`, `center` (or `centre`), `right` | `left` |
| `text` | `max_minutes` | num, min | 1 to 1440 | 240 |
| `qr` | `module_mm` | num, mm | 0.2 to 10 | 1 |
| `qr` | `line_mm` | num, mm | 0.02 to `module_mm` | 0.1 |
| `qr` | `power_percent` | num, % | above 0, to 100 | 20 |
| `qr` | `speed_mm_min` | num, mm/min | 1 to 30000 | 1000 |
| `qr` | `passes` | int | 1 to 20 | 1 |
| `qr` | `max_bytes` | int | 1 to 78 | 40 |
| `qr` | `max_version` | int | 1 to 4 | 4 |
| `qr` | `ecc` | word | `L`, `M`, `Q`, `H` | `M` |
| `qr` | `max_size_mm` | num, mm | 1 to 1000 | 100 |
| `qr` | `max_lines` | int | 1 to 1000000 | 100000 |
| `qr` | `invert`, `mirror` | switch | | `off` |
| `qr` | `overscan_mm` | num, mm | 0 to 20 | 0 |
| `qr` | `max_minutes` | num, min | 1 to 1440 | 240 |
| `qr` | `border_modules` | int | 0 to 8 | 0 |
| `barcode` | `module_mm` | num, mm | 0.1 to 5 | 0.4 |
| `barcode` | `height_mm` | num, mm | 1 to 100 | 10 |
| `barcode` | `line_mm` | num, mm | 0.02 to `module_mm` | 0.1 |
| `barcode` | `power_percent` | num, % | above 0, to 100 | 20 |
| `barcode` | `speed_mm_min` | num, mm/min | 1 to 30000 | 1000 |
| `barcode` | `passes` | int | 1 to 20 | 1 |
| `barcode` | `max_chars` | int | 1 to 80 | 20 |
| `barcode` | `max_width_mm` | num, mm | 1 to 1000 | 150 |
| `barcode` | `max_lines` | int | 1 to 1000000 | 100000 |
| `barcode` | `max_minutes` | num, min | 1 to 1440 | 240 |
| `barcode` | `mirror` | switch | | `off` |
| `marks` | `arm_mm` | num, mm | 1 to 100 | 5 |
| `marks` | `margin_mm` | num, mm | 0 to 50 | 0 |
| `marks` | `power_percent` | num, % | above 0, to 100 | 10 |
| `marks` | `speed_mm_min` | num, mm/min | 1 to 30000 | 1000 |
| `marks` | `passes` | int | 1 to 20 | 1 |
| `marks` | `centre_cross` | switch | | `off` |

### 2.6 Server

| Key of `[server]` | Type | Allowed | Default |
| --- | --- | --- | --- |
| `server_address` | `host:port` or URL | no space or control character; empty is no server | empty |
| `server_token` | secret, MUST NOT be in a project | no space or control character | empty |
| `server_machine` | identifier | letters, digits, `_`, `-`; up to 64 | empty |
| `server_timeout_s` | int, s | 1 to 120 | 15 |
| `server_retries` | int | 0 to 5 | 2 |
| `server_mdns` | switch | | `off` |
| `server_station_key` | secret, MUST NOT be in a project | empty, or starts with `eh3dst_` with no space | empty |
| `server_plain_any_host` | switch | | `off` |
| `server_tls_pin` | list, commas | SHA-256 fingerprints of 64 hexadecimal digits, `:` allowed | empty |
| `server_tls_pinning` | switch | | `on` |
| `server_token_keychain` | switch | | `on` |

### 2.7 Layers

`[defaults]` gives the settings of every layer. `[layer NAME]` (at most 256) gives those of one layer or colour; it starts from `[defaults]`, wherever `[defaults]` appears. A `[layer NAME]` without keys is valid.

`[sublayer LAYER/LABEL]` is an extra pass over a layer. The name is split at the last `/`. The file MUST hold `[layer LAYER]`. `LABEL` is 1 to 40 ASCII letters, digits, `-` or `_`. A sublayer starts from the settings of its layer. At most 8 per layer and 512 in all.

The three kinds of section take the same keys.

| Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- |
| `mode` | word | `cut`, `engrave`, `skip` (or `off`) | `cut` |
| `power` | num, % | 0.001 to 100, not above the machine power limit | 50 |
| `speed` | num, mm/min | 1 to 30000, not above the machine speed limit | 600 |
| `passes` | int | 1 to `max_passes` | 1 |
| `focus_step` | num, mm per pass | -20 to 20; `abs(focus_step) * (passes - 1)` at most 100 | 0 |
| `kerf` | num, mm | 0 to 5 | 0 |
| `kerf_side` | word | `none` (or `off`), `auto`, `inside` (or `in`), `outside` (or `out`) | `none` |
| `tabs` | int | 0 to 100 | 0 |
| `tab_width` | num, mm | 0 to 100 | 1 |
| `perf_cut`, `perf_gap` | num, mm | both 0, or both 0.1 to 100 | 0 |
| `hatch_angle` | num, degrees | -360 to 360 | 0 |
| `hatch_spacing` | num, mm | 0.01 to 5 | 0.1 |
| `hatch_cross` | switch | | `off` |
| `air` | switch | the air assist blows in this layer; it needs `air_command` | `off` |
| `order` | num | clipped to -1000000 to 1000000, fraction dropped; lowest first, engraving before cutting | 0 |

With `mode = skip`, the values are read but their ranges and the machine limits are not checked.

### 2.8 A file read from a project

A program that opens a project MUST NOT let its settings loosen the limits, interlocks or forbidden zones of the person. PHOENIX-LASER does the following.

| From the project file | Treatment |
| --- | --- |
| `[server]`, `[send]`, `[journal]`, `[grbl]`, `[interlocks]`, `[paths]`, `[macros]`, `[presets]`, `[camera]`, `air_command`, `key.` lines, profiles, attachments limits | replaced by the person's |
| `[zone]` | the person's zones are added to those of the file |
| `max_power_percent`, `max_speed_mm_min`, `max_pilot_percent`, `s_max`, `max_passes`, `[limits]`, the maximums of `[live]`, the limits of `qr`, `barcode`, `text`, `trace` and `order`, `verify` `overscan_mm` and `arc_tolerance_mm` | the lower of the two |
| `s_max_mismatch_warns` | the person's |
| bed size | the person's when known |

A limit of the person that is not in this table MUST also be treated as the stricter of the two.

### 2.9 Example

```
[machine]
bed_x_mm = 300
bed_y_mm = 200
max_power_percent = 80

[defaults]
power = 30
speed = 900

[layer #ff0000]
mode = cut
power = 70
speed = 300
passes = 2

[zone clamp]
x_mm = 0
y_mm = 0
width_mm = 20
height_mm = 10
```

### 2.10 Sections of the person

These sections are of the computer of the person. A writer MUST NOT put them in a project: programs up to 0.2.8 refuse the whole file for a section they do not know. A reader ignores them there.

| Section | Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- | --- |
| `macros` | `file` | text | a file of macros, or `none` | none |
| `presets` | `book` | text | a file of presets, `default` or `none` | `default` |
| `camera` | `columns`, `rows` | int | dots of the calibration board | 5, 4 |
| `camera` | `pitch_mm` | num, mm | 1 to 1000 | 50 |
| `camera` | `first_x_mm`, `first_y_mm` | num, mm | -100000 to 100000 | 20 |
| `camera` | `max_error_px` | num, pixels | 0.05 to 20 | 1 |

## 3. settings/materials.cfg

Sections `[material NAME]` only; the word `material` is accepted in any case. `NAME` is 1 to 80 characters without control characters. At most 500 materials. Two names that are equal without regard to case refuse the file.

Keys are case sensitive. A key given twice in a section takes its last value. Every key is optional: an absent one leaves the value of the job as it is.

| Key | Type, unit | Allowed |
| --- | --- | --- |
| `note` | text | at most 300 characters, no control character |
| `power` | num, % | 0.001 to 100 |
| `speed` | num, mm/min | 1 to 30000 |
| `passes` | int | 1 to 1000 |
| `focus_step` | num, mm | -20 to 20 |
| `kerf` | num, mm | 0 to 5 |
| `hatch_spacing` | num, mm | 0.01 to 5 |
| `hatch_angle` | num, degrees | -360 to 360 |
| `hatch_cross` | switch | |
| `dot` | num, mm | 0.01 to 5 |
| `overscan` | num, mm | 0 to 50 |
| `dither` | word | `fs` (or `floyd-steinberg`), `atkinson`, `threshold`, `bayer` (or `ordered`), `jarvis`, `stucki`, `sierra`, `burkes`, `halftone`, `newsprint` |
| `threshold` | int | 0 to 255; 128 is used when `dither = threshold` and the key is absent |
| `gamma` | num | 0.1 to 10 |
| `contrast`, `brightness` | num | -100 to 100 |
| `invert`, `auto_level` | switch | |
| `verified` | switch | `off`: values only to start from; absent: nothing said |
| `max_power` | num, % | 0.001 to 100 |
| `max_speed` | num, mm/min | 1 to 30000 |

A `power` above the `max_power` of the same material, or a `speed` above its `max_speed`, refuses the file.

```
[material birch plywood 3 mm cut]
note = two passes
verified = off
power = 70
speed = 300
passes = 2
max_power = 80
```

## 4. settings/objects.cfg

Changes the settings of single objects of the drawing.

* At most 20000 lines, each at most 512 characters.
* Sections: `[objects]` and `[object ID]`. The words are accepted in any case.
* Keys are accepted in any case, unlike the other two files.
* `ID` is 1 to 70 ASCII letters, digits, `_`, `-`, `.` or `~`, and is case sensitive. The same `ID` twice refuses the file.
* In `[object ID]`, a key given twice refuses the file, and a section with no key is refused.
* In `[objects]`, a repeated key takes its last value.

| Section | Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- | --- |
| `objects` | `on_excess` | word | `reject`, `clamp` | `reject` |
| `objects` | `max_overrides` | num, whole | 1 to 1000 | 1000 |
| `object ID` | `power` | num, % | above 0, to 100 | that of the layer |
| `object ID` | `speed` | num, mm/min | 1 to 30000 | that of the layer |
| `object ID` | `passes` | num, whole | 1 to 1000 | that of the layer |
| `object ID` | `mode` | word | `cut`, `engrave`, `skip` (or `off`) | that of the layer |
| `object ID` | `layer` | text | 1 to 64 characters, no comma or control character; compared in lower case | its own layer |

More `[object ID]` sections than `max_overrides` refuses the file.

An override can only make an object safer than its layer. When a job is made, a power above that of the layer or a speed below it is an error (`reject`) or is brought to the limit (`clamp`). An `ID` that the drawing does not have, or a `layer` that the job does not have, is an error. The limits of the machine always apply.

```
[objects]
on_excess = clamp

[object rect12]
power = 20
passes = 2
```
