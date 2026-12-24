# Text formats of branch `3dp`, format 1.0

`settings/slice.txt` (slice settings) and `profiles/printer.txt` (printer profile). Both are described by the files that `3dp.json` names (`../branches/3dp.md`).

## 1. Common line syntax

| Rule | Behaviour |
| --- | --- |
| Encoding | UTF-8. A writer MUST write UTF-8. The reader replaces invalid bytes with U+FFFD before parsing. |
| Byte order mark | A writer MUST NOT write one. It is not stripped: the first line then fails (no `=`, or an unknown key). |
| Line ends | LF or CR LF. A lone CR does not end a line. |
| Line | `key = value`. Spaces around the key and the value are removed. The first `=` separates them. |
| Blank lines | Ignored. |
| Comments | A line whose first non-blank character is `#`. In a setting line, a space followed by `#` cuts the value there. `;` does not start a comment. |
| Sections | None. A `[name]` line is an error. |
| Keys | Case sensitive. A key that is empty or holds white space is an error. |
| Size | At most 1 MiB of text for either file (`profiles/printer.txt` has a lower limit, section 3). |

Numbers are decimal (`0.2`, `200`, `1e2`) and finite. A whole number takes no decimal point. A switch is `on`, `true`, `yes` or `1`, or `off`, `false`, `no` or `0`, in any case. A word of a list of choices is accepted in any case. A value out of range is an error: it is never clipped.

Neither format has a key for a secret, and an unknown key is refused in both, except in a file read from a project, where it is ignored (`../branches/common-rules.md`). A writer SHOULD NOT put passwords, tokens or access codes in comments or free text.

## 2. settings/slice.txt

### 2.1 Reading

* Every key is optional. An absent key has the default below. An empty file is all defaults.
* An unknown key, a line without `=`, or a bad value is an error that names the line. The branch `3dp` is then not opened. In a file read from a project an unknown key is ignored instead.
* A key given more than once takes its last value. Every occurrence must be valid.
* After all lines, the rules of 2.3 are checked on the whole set, defaults included.

A writer of the suite writes all 90 keys, in the order of the table, as `key = value` with LF and no comments.

A program that opens a project keeps the person's own `max_layers`, `max_points_per_layer`, `max_gcode_lines` and `max_support_samples`; the window of PHOENIX-3DP does this. These four protect the computer.

### 2.2 Keys

`num` is a number, `int` a whole number. Ranges include both ends.

| Key | Type, unit | Allowed | Default |
| --- | --- | --- | --- |
| `layer_height_mm` | num, mm | 0.05 to 1 | 0.2 |
| `first_layer_height_mm` | num, mm | 0.05 to 1 | 0.2 |
| `nozzle_diameter_mm` | num, mm | 0.1 to 2 | 0.4 |
| `line_width_mm` | num, mm | 0.1 to 2.5 | 0.45 |
| `perimeters` | int | 1 to 10 | 2 |
| `top_layers` | int | 0 to 50 | 4 |
| `bottom_layers` | int | 0 to 50 | 4 |
| `infill_percent` | num, % | 0 to 100 | 20 |
| `filament_diameter_mm` | num, mm | 1 to 3.5 | 1.75 |
| `extrusion_multiplier` | num | 0.5 to 1.5 | 1 |
| `nozzle_c` | num, deg C | 0 to 500 | 210 |
| `bed_c` | num, deg C | 0 to 200 | 60 |
| `chamber_c` | num, deg C | 0 to 120; 0 is off | 0 |
| `fan_percent` | num, % | 0 to 100 | 100 |
| `fan_from_layer` | int, layer from 0 | 0 to 100000 | 3 |
| `first_layer_speed_mm_s` | num, mm/s | 1 to 1000 | 20 |
| `perimeter_speed_mm_s` | num, mm/s | 1 to 1000 | 40 |
| `external_perimeter_speed_mm_s` | num, mm/s | 1 to 1000 | 30 |
| `infill_speed_mm_s` | num, mm/s | 1 to 1000 | 60 |
| `travel_speed_mm_s` | num, mm/s | 1 to 1000 | 150 |
| `z_speed_mm_s` | num, mm/s | 0.1 to 1000 | 10 |
| `max_speed_mm_s` | num, mm/s | 1 to 1000 | 200 |
| `retract_mm` | num, mm | 0 to 20 | 1 |
| `retract_speed_mm_s` | num, mm/s | 1 to 200 | 30 |
| `retract_min_travel_mm` | num, mm | 0 to 100 | 2 |
| `end_lift_mm` | num, mm | 0 to 100 | 10 |
| `placement` | word | `center` (or `centre`), `origin` | `center` |
| `bed_margin_mm` | num, mm | 0 to 100 | 0 |
| `thin_regions` | word | `skip`, `refuse` | `skip` |
| `max_layers` | int | 1 to 100000 | 5000 |
| `max_points_per_layer` | int | 100 to 10000000 | 200000 |
| `max_gcode_lines` | int | 1000 to 100000000 | 5000000 |
| `infill_pattern` | word | `rectilinear`, `grid`, `gyroid` | `rectilinear` |
| `seam` | word | `nearest`, `aligned`, `rear`, `corner` | `nearest` |
| `width_variation_percent` | num, % | 0 to 50; 0 is off | 0 |
| `solid_infill_speed_mm_s` | num, mm/s | 1 to 1000 | 50 |
| `bridge_speed_mm_s` | num, mm/s | 1 to 1000 | 25 |
| `bridge_flow_ratio` | num | 0.5 to 1.5 | 0.95 |
| `bridge_fan_percent` | num, % | 0 to 100 | 100 |
| `max_bridge_span_mm` | num, mm | 0 to 1000; 0 is no limit | 100 |
| `supports` | word | `off`, `buildplate`, `everywhere` | `off` |
| `support_spacing_mm` | num, mm | 1 to 20 | 3 |
| `support_overhang_angle_deg` | num, degrees | 1 to 89 | 50 |
| `support_xy_gap_mm` | num, mm | 0 to 5 | 0.4 |
| `support_z_gap_layers` | int | 0 to 10 | 1 |
| `support_speed_mm_s` | num, mm/s | 1 to 1000 | 50 |
| `max_support_samples` | int | 1000 to 2000000000 | 5000000 |
| `z_hop_mm` | num, mm | 0 to 10; 0 is off | 0 |
| `fan_ramp_layers` | int | 0 to 1000 | 0 |
| `accel_mm_s2` | num, mm/s2 | 50 to 100000 | 3000 |
| `corner_speed_mm_s` | num, mm/s | 0.5 to 100 | 8 |
| `adhesion` | word | `none`, `skirt`, `brim`, `raft` | `none` |
| `skirt_loops` | int | 1 to 20 | 2 |
| `skirt_distance_mm` | num, mm | 0 to 30 | 3 |
| `brim_width_mm` | num, mm | 0 to 30 | 5 |
| `raft_layers` | int | 1 to 10 | 2 |
| `raft_air_gap_mm` | num, mm | 0 to 1 | 0.1 |
| `raft_margin_mm` | num, mm | 0 to 20 | 3 |
| `min_layer_time_s` | num, s | 0 to 600; 0 is off | 0 |
| `min_speed_mm_s` | num, mm/s | 1 to 1000 | 10 |
| `retract_adaptive` | switch | | `off` |
| `retract_full_travel_mm` | num, mm | 1 to 500 | 20 |
| `retract_min_percent` | num, % | 0 to 100 | 30 |
| `vase_mode` | switch | | `off` |
| `pressure_advance` | num | 0 to 2; 0 is off | 0 |
| `ironing` | switch | | `off` |
| `ironing_flow_percent` | num, % | 1 to 30 | 10 |
| `ironing_speed_mm_s` | num, mm/s | 1 to 1000 | 20 |
| `adaptive_layers` | switch | | `off` |
| `adaptive_min_layer_mm` | num, mm | 0.04 to 1 | 0.08 |
| `adaptive_max_layer_mm` | num, mm | 0.04 to 1 | 0.28 |
| `adaptive_cusp_mm` | num, mm | 0.005 to 0.5 | 0.05 |
| `elephant_foot_mm` | num, mm | 0 to 2 | 0 |
| `max_volumetric_flow_mm3_s` | num, mm3/s | 0 to 100; 0 is no limit | 0 |
| `support_interface_layers` | int | 0 to 10; 0 is off | 0 |
| `support_interface_spacing_mm` | num, mm | 0.2 to 5 | 0.8 |
| `support_style` | word | `grid`, `tree` | `grid` |
| `support_tree_angle_deg` | num, degrees | 0 to 60 | 40 |
| `support_tree_tip_radius_mm` | num, mm | 0.1 to 5 | 0.4 |
| `support_tree_max_radius_mm` | num, mm | 0.1 to 20 | 3 |
| `overhang_speed_mm_s` | num, mm/s | 0 to 1000; 0 is off | 0 |
| `first_layer_nozzle_c` | num, deg C | 0 to 500; 0 means `nozzle_c` | 0 |
| `first_layer_bed_c` | num, deg C | 0 to 200; 0 means `bed_c` | 0 |
| `infill_overlap_percent` | num, % of line width | 0 to 50 | 0 |
| `external_perimeters_first` | switch | | `off` |
| `retract_only_crossing` | switch | | `off` |
| `wipe_mm` | num, mm | 0 to 10; 0 is off | 0 |
| `pause_at_layers` | list of int, layers from 1 | `none`, empty, or up to 20 numbers from 2 to 100000, strictly rising, separated by commas | `none` |
| `progress_marks` | switch | | `on` |
| `skirt_min_length_mm` | num, mm | 0 to 10000; 0 is off | 0 |

### 2.3 Rules between keys

All of these MUST hold, or the file is refused.

* `layer_height_mm` and `first_layer_height_mm` are at most 80 % of `nozzle_diameter_mm`.
* `line_width_mm` is 80 % to 200 % of the nozzle and not smaller than either layer height.
* `first_layer_speed_mm_s`, `perimeter_speed_mm_s`, `external_perimeter_speed_mm_s`, `infill_speed_mm_s`, `travel_speed_mm_s`, `z_speed_mm_s`, `retract_speed_mm_s`, `solid_infill_speed_mm_s`, `bridge_speed_mm_s`, `support_speed_mm_s` and `overhang_speed_mm_s` are at most `max_speed_mm_s`. This applies to defaults too.
* `overhang_speed_mm_s` is 0 or at least 1. `max_volumetric_flow_mm3_s` is 0 or at least 1.
* With `support_interface_layers` above 0, `support_interface_spacing_mm` is at least `line_width_mm`.
* With `width_variation_percent` above 0, the narrowest line `line_width_mm * (1 - p/100)` is at least 60 % of the nozzle and not smaller than either layer height.
* With `supports` other than `off`, `support_spacing_mm` is at least `line_width_mm`.
* With `support_style = tree`, the maximum radius is not under the tip radius.
* `z_hop_mm` is 0 or at least half of `layer_height_mm`.
* With `adhesion = brim`, `brim_width_mm` is at least `line_width_mm`.
* With `min_layer_time_s` above 0, `min_speed_mm_s` is at most `max_speed_mm_s`.
* `vase_mode = on` needs `supports = off`, `ironing = off`, `adaptive_layers = off` and an adhesion other than `raft`.
* `ironing = on` needs `top_layers` above 0 and `ironing_speed_mm_s` at most `max_speed_mm_s`.
* With `adaptive_layers = on`, the minimum is not above the maximum, and the maximum is at most 80 % of the nozzle.
* `elephant_foot_mm` is 0 or less than `line_width_mm * perimeters`.

### 2.4 Example

A partial file is valid.

```
# 0.4 mm nozzle
layer_height_mm = 0.2
line_width_mm = 0.45
nozzle_c = 215
bed_c = 60
supports = buildplate
pause_at_layers = 10,25
```

## 3. profiles/printer.txt

### 3.1 Reading

* At most 16 KiB (16384 bytes).
* Every key is one of the table. An unknown key is an error, except in a profile read from a project, where it is ignored.
* A key given more than once takes its **first** value. This is the opposite of `slice.txt`.
* A missing required key or a bad value refuses the profile. A profile that is refused does not stop the opening of the project: the reader reports it and leaves it out.
* A profile from a project can only lower the build volume and the temperature limits of the person's printer profile with the same `id`. Higher figures, and every other key, are not taken. A profile of another `id` has no effect.

The stored bytes are the text the writer was given. A writer of the suite checks it before storing it.

### 3.2 Keys

| Key | Type, unit | Allowed | Required, or default |
| --- | --- | --- | --- |
| `id` | text | lower case `a-z`, digits, `-`; not empty | required |
| `vendor` | text | not empty, no control character | required |
| `model` | text | not empty, no control character | required |
| `technology` | word | `fdm`, `msla` | required |
| `dialect` | word | `marlin`, `klipper`, `rrf` (or `reprapfirmware`), `bambu`, `msla`. `msla` is required for `technology = msla` and forbidden for `fdm` | required |
| `connectivity` | list, commas | `moonraker`, `octoprint`, `prusalink`, `duet`, `bambu-lan`, `bambu-cloud`, `elegoolink`, `serial`, `sd`; at least one | required |
| `volume_x_mm` | num, mm | 1 to 5000 | required |
| `volume_y_mm` | num, mm | 1 to 5000 | required |
| `volume_z_mm` | num, mm | 1 to 5000 | required |
| `nozzles_mm` | list of num, mm, commas | each 0.1 to 2. `fdm`: at least one. `msla`: none | required for `fdm` |
| `nozzle_max_c` | num, deg C | 1 to 600 | required for `fdm` |
| `bed_max_c` | num, deg C | 1 to 200 | required for `fdm` |
| `chamber_max_c` | num, deg C | 1 to 200, or empty | absent or empty: no heated chamber |
| `multimaterial` | text | free | absent or empty: none |
| `limit_source` | word | `maker`, `default` (or `conservative`), `owner` | `owner` |
| `verified` | switch | | `off` |

With `technology = msla`, the keys `nozzle_max_c`, `bed_max_c` and `chamber_max_c` are accepted and ignored.

A value cannot contain a space followed by `#`, because that starts a comment.

### 3.3 Example

```
id = example-250
vendor = Example
model = Example 250
technology = fdm
volume_x_mm = 250
volume_y_mm = 250
volume_z_mm = 250
nozzles_mm = 0.4,0.6
dialect = klipper
connectivity = moonraker,sd
nozzle_max_c = 300
bed_max_c = 110
limit_source = owner
verified = off
```
