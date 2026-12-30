# Text files of the branch `cnc`, format 1.0

`cnc/settings/tools.txt` (key `tools` of `cnc.json`) is a table of tools. `cnc/settings/motion.txt` (key `motion`) holds the motion values. Both are the own file formats of PHOENIX-CNC and are stored byte for byte. The values of a project are never applied to a machine by opening it.

## Common rules

| Rule | Behaviour |
| --- | --- |
| Encoding | UTF-8. A byte order mark at the start is ignored. Invalid sequences are read as U+FFFD and are not refused. |
| Refused | UTF-16 (by its byte order mark, or by zero bytes between the letters) and any other file that holds a zero byte. |
| Lines | Ended by LF or CR LF. Spaces at both ends of a line are ignored. |
| Comments | A line whose first character is `#` or `;` is a comment. There are no comments at the end of a line. |
| Size | A writer takes at most 16 KiB for each file. |
| Writing into a project | The whole file MUST be valid: one line that cannot be used refuses the save and nothing is written. A file with only comments, or an empty one, is valid. |
| Opening a project | The two files are returned as they are and are not checked. |

Numbers are decimal numbers with `.` as the decimal mark; an exponent is accepted, `inf` and `nan` are refused.

## `settings/tools.txt`

One tool on each line:

```
tool = NUMBER | name=TEXT | diameter=MM | length=MM | flutes=N | reach=MM | life=MIN | used=MIN
```

The line starts with `tool`, `=` and the number. The other fields are `key=value`, separated by `|`, in any order. `tool` and the keys are read without regard to case, and spaces around keys and values are ignored.

| Field | Type and unit | Range | Default | Meaning |
| --- | --- | --- | --- | --- |
| `tool` | whole number | 1 to 255 | required | Tool number |
| `name` | text | at most 40 characters | empty | Name given by the operator |
| `diameter` | number, mm | above 0, at most 1000 | required | Diameter |
| `length` | number, mm | -10000 to 10000 | 0 | Length offset |
| `flutes` | whole number | 0 to 64 | 0 (not said) | Number of flutes |
| `reach` | number, mm | 0 to 10000 | 0 (depth not checked) | Length below the holder |
| `life` | number, minutes | 0 to 100000 | 0 (wear not followed) | Life of the tool |
| `used` | number, minutes | 0 to 100000 | 0 | Minutes already worked |

In a name, control characters and `=` become spaces, runs of spaces become one, and the text is cut at 40 characters. A `|` cannot be part of a name. A `name` field with nothing left refuses the line.

A reader handles faults as follows.

- An unknown key is ignored.
- A key written twice in a line: the last value counts. An invalid value refuses the line wherever it is.
- A tool number written on a second line: the first line stays, the later one is left out.
- A table holds at most 64 tools; later lines are left out.
- A line with a bad value, a field without `=` (including a `|` at the end), or that does not start with `tool =`, is left out.

Every line left out is reported with its number. A writer into a project refuses a table with any such line. The CSV and LinuxCNC tables that PHOENIX-CNC can import are not valid contents of this file.

The program writes the fields in the order above, with up to 4 decimals. It leaves out `name` when empty, `length` when 0 and `flutes`, `reach`, `life` and `used` when not above 0.

The file has no key for a secret.

Example:

```
# tools of the machine
tool = 1 | name=V bit 30 deg | diameter=0.2 | flutes=1
tool = 2 | name=End mill 1 mm | diameter=1 | length=-12.5 | flutes=2 | reach=6 | life=240 | used=15.5
tool = 7 | diameter=3.175
```

## `settings/motion.txt`

Lines of the form `key = value`. The line is split at the first `=`. Keys are read without regard to case. A missing key has its default.

Value types:

- **switch**: `on`, `yes`, `true`, `1` or `off`, `no`, `false`, `0`, in any case.
- **number**: inside the range, both ends included.
- **whole**: the same, and a fraction is cut off (`2.7` is read as 2). The `klipper.` whole numbers are different: digits only, a fraction is refused.

A reader handles faults as follows.

- An unknown key, a line without `=`, a value of the wrong type or outside its range: the line is reported and the default stays.
- A key written twice: the first line counts and each later one is reported, even when the first was invalid.
- Only the first 512 lines are read; later lines are ignored without a report.
- A writer into a project refuses a file with any reported line.

### Secrets

`klipper.api_key` (the credential of a Moonraker link: 1 to 256 printable ASCII characters without spaces) is a key of the operator's own file only. It MUST NOT be stored in a project. A writer refuses a motion file in which any line, at any position and in any case, gives this key a value. A writer MUST NOT leave a credential in a comment either. The program never writes the value out.

### Planner and guard

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `accel_x`, `accel_y` | number, mm/s2 | 1 to 100000 | 50 |
| `accel_z` | number, mm/s2 | 1 to 100000 | 25 |
| `max_rate_x`, `max_rate_y` | number, mm/min | 1 to 1000000 | 1500 |
| `max_rate_z` | number, mm/min | 1 to 1000000 | 600 |
| `junction_deviation` | number, mm | 0.0001 to 10 | 0.01 |
| `min_speed` | number, mm/min | 1 to 10000 | 60 |
| `arcs` | switch | | off |
| `arc_tolerance` | number, mm | 0.0001 to 5 | 0.01 |
| `lookahead` | whole, moves | 1 to 4096 | 32 |
| `guard` | switch | | on |
| `guard_status_retries` | whole | 0 to 10 | 2 |
| `guard_stop_on_silence` | switch | | on |
| `guard_check_position` | switch | | on |
| `guard_max_jump` | number, mm | 0.1 to 100000 | 250 |
| `guard_refuse_untrusted_position` | switch | | on |
| `jog_one_order` | switch | | on |
| `jog_stale_ms` | whole, ms | 20 to 60000 | 300 |
| `jog_cancel_crossing` | switch | | on |

### Importers and post-processor scripts

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `import_max_bytes` | whole, bytes | 1024 to 268435456 | 8388608 |
| `import_max_points` | whole | 16 to 10000000 | 500000 |
| `import_max_ms` | whole, ms | 100 to 600000 | 10000 |
| `import_depth`, `import_pass` | number, mm | 0.001 to 1000 | 1, 0.5 |
| `import_feed`, `import_plunge` | number, mm/min | 1 to 100000 | 300, 100 |
| `import_safe_z` | number, mm | 0.1 to 1000 | 5 |
| `import_curve_tolerance` | number, mm | 0.0005 to 5 | 0.05 |
| `import_fill` | switch | | off |
| `import_fill_tool` | number, mm | 0.02 to 100 | 1 |
| `import_fill_step` | number, mm | 0.01 to 100; one wider than the tool counts as the tool | 0.5 |
| `post_scripts` | switch | | off |
| `post_script_fuel` | whole, steps | 1000 to 10000000000 | 20000000 |
| `post_script_memory_kb` | whole, KiB | 256 to 1048576 | 65536 |
| `post_script_max_lines` | whole | 1 to 10000000 | 1000000 |
| `post_script_max_bytes` | whole, bytes | 1024 to 1073741824 | 67108864 |
| `post_script_max_file` | whole, bytes | 64 to 1048576 | 65536 |

### Boards

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `pcb_tool` | number, mm | 0.02 to 10 | 0.2 |
| `pcb_passes` | whole | 1 to 10 | 2 |
| `pcb_stepover` | number, mm | 0.01 to 10 | 0.1 |
| `pcb_res` | number, mm | 0.002 to 1 | 0.05 |
| `pcb_depth` | number, mm | 0.001 to 10 | 0.05 |
| `pcb_feed`, `pcb_plunge` | number, mm/min | 1 to 100000 | 200, 60 |
| `pcb_drill_depth`, `pcb_peck` | number, mm | 0.01 to 100 | 1.8, 0.6 |
| `pcb_drill_feed` | number, mm/min | 1 to 100000 | 60 |
| `pcb_retract` | number, mm | 0.1 to 100 | 1 |
| `pcb_profile_tool` | number, mm | 0.1 to 20 | 1 |
| `pcb_profile_depth`, `pcb_profile_pass` | number, mm | 0.01 to 100 | 1.7, 0.6 |
| `pcb_profile_feed` | number, mm/min | 1 to 100000 | 150 |
| `pcb_join` | number, mm | 0.0001 to 1 | 0.01 |
| `pcb_rpm` | number, rpm (0: spindle not started) | 0 to 1000000 | 0 |
| `pcb_mirror_bottom` | switch | | on |
| `pcb_zero_origin` | switch | | off |
| `pcb_tool_change_m6` | switch | | off |
| `pcb_allow_assumed_drill` | switch | | off |
| `pcb_drill_format` | name, any case | `ask` or empty, `mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz` | `ask` |
| `pcb_max_cells` | whole | 1000 to 1000000000 | 16000000 |

### Simulated cable and tool setter

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `wire_seed` | whole | 0 to 9007199254740991 | 1 |
| `wire_chunk_max` | whole, bytes (0: whole) | 0 to 512 | 0 |
| `wire_noise`, `wire_flip` | whole, per thousand | 0 to 1000 | 0 |
| `marlin_numbering` | switch | | off |
| `setter_x`, `setter_y`, `setter_start_z` | number, mm | -100000 to 100000 | 0 |
| `setter_max_travel` | number, mm | 0.1 to 1000 | 60 |
| `setter_feed` | number, mm/min | 1 to 5000 | 60 |
| `setter_retract` | number, mm | 0.1 to 1000 | 5 |
| `setter_height` | number, mm | -1000 to 1000 | 0 |
| `setter_confirm` | switch | | on |

### Wizards: drill array and pockets

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `drill_array` | switch | | off |
| `array_columns`, `array_rows` | whole | 1 to 100000 | 4, 3 |
| `array_pitch_x`, `array_pitch_y` | number, mm | 0.01 to 100000 | 10 |
| `array_x`, `array_y` | number, mm | -100000 to 100000 | 0 |
| `array_depth` | number, mm | 0.01 to 1000 | 2 |
| `array_safe_z` | number, mm | 0.1 to 1000 | 5 |
| `array_feed` | number, mm/min | 1 to 100000 | 100 |
| `array_rpm` | number, rpm | 0 to 1000000 | 0 |
| `array_max_holes` | whole | 1 to 100000 | 2500 |
| `pocket_rect` | switch | | off |
| `rect_x`, `rect_y` | number, mm | -100000 to 100000 | 0 |
| `rect_width`, `rect_height` | number, mm | 0.01 to 100000 | 40, 25 |
| `rect_depth`, `rect_step`, `rect_tool`, `rect_stepover` | number, mm | 0.01 to 1000 | 3, 1, 6, 3 |
| `rect_safe_z` | number, mm | 0.1 to 1000 | 5 |
| `rect_feed`, `rect_plunge` | number, mm/min | 1 to 100000 | 600, 150 |
| `rect_rpm` | number, rpm | 0 to 1000000 | 0 |
| `rect_max_ops` | whole | 1 to 100000 | 2000 |
| `pocket_round` | switch | | off |
| `round_x`, `round_y` | number, mm | -100000 to 100000 | 0 |
| `round_diameter` | number, mm | 0.01 to 100000 | 30 |
| `round_depth`, `round_step`, `round_tool`, `round_stepover` | number, mm | 0.01 to 1000 | 3, 1, 6, 3 |
| `round_safe_z` | number, mm | 0.1 to 1000 | 5 |
| `round_feed`, `round_plunge` | number, mm/min | 1 to 100000 | 600, 150 |
| `round_rpm` | number, rpm | 0 to 1000000 | 0 |
| `round_max_ops` | whole | 1 to 100000 | 2000 |

### Stock simulation, height correction and cycles

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `stock_sim` | switch | | off |
| `stock_x`, `stock_y` | number, mm | 0.01 to 100000 | 100 |
| `stock_z` | number, mm | 0.01 to 1000 | 10 |
| `stock_x0`, `stock_y0` | number, mm | -100000 to 100000 | 0 |
| `stock_cell`, `stock_tool` | number, mm | 0.01 to 1000 | 1, 3 |
| `stock_max_cells` | whole | 1 to 100000000 | 1000000 |
| `autolevel` | switch | | off |
| `autolevel_segment` | number, mm | 0.05 to 1000 | 2 |
| `autolevel_max_reach` | number, mm | 0.001 to 50 | 1 |
| `autolevel_arcs` | switch | | off |
| `autolevel_arc_tolerance` | number, mm | 0.001 to 1 | 0.01 |
| `cycle_dialect` | name, any case | `linuxcnc`, `none`, `fanuc-mill`, `fanuc-lathe` | `linuxcnc` |
| `cycle_shift` | name, any case | `none`, `+x`, `-x`, `+y`, `-y` | `none` |

### Probing of a part

The cycle that measures a part that is already on the table. It is off by default, and the program runs it against its simulated part only.

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `part_probe` | switch | | off |
| `part_probe_shape` | name | `boss`, `bore`, `round_boss`, `round_bore` | `boss` |
| `part_probe_width`, `part_probe_height` | number, mm; the diameter of a round part is the width | 0.1 to 100000 | 40, 30 |
| `part_probe_tip` | number, mm | 0.1 to 100 | 2 |
| `part_probe_clearance` | number, mm | 0.5 to 100 | 5 |
| `part_probe_depth` | number, mm | 0.1 to 1000 | 4 |
| `part_probe_feed` | number, mm/min | 1 to 1000 | 50 |
| `part_probe_sim_x`, `part_probe_sim_y` | number, mm | -1000 to 1000 | 1.2, -0.8 |
| `part_probe_sim_oversize` | number, mm | -1000 to 1000 | 0 |

### Klipper link

| Key | Type, unit | Range | Default |
| --- | --- | --- | --- |
| `klipper.host` | text | 1 to 253 characters; see below | `127.0.0.1` |
| `klipper.allow_non_local` | switch | | off |
| `klipper.port` | whole | 1 to 65535 | 7125 |
| `klipper.connect_timeout_ms` | whole, ms | 100 to 60000 | 3000 |
| `klipper.read_timeout_ms` | whole, ms | 100 to 120000 | 5000 |
| `klipper.answer_timeout_ms` | whole, ms | 100 to 600000 | 30000 |
| `klipper.response_wait_ms` | whole, ms | 1000 to 86400000 | 14460000 |
| `klipper.max_response_bytes` | whole, bytes | 1024 to 16777216 | 1048576 |
| `klipper.max_header_bytes` | whole, bytes | 512 to 65536 | 16384 |
| `klipper.max_in_flight` | whole | 1 to 16 | 4 |
| `klipper.line_timeout_ms` | whole, ms | 100 to 600000 | 5000 |
| `klipper.homing_timeout_ms` | whole, ms | 1000 to 3600000 | 120000 |
| `klipper.jog_timeout_ms` | whole, ms | 1000 to 3600000 | 60000 |
| `klipper.busy_limit_s` | whole, s | 0 to 14400 | 14400 |
| `klipper.api_key` | secret | MUST NOT be stored in a project | none |

The host is `localhost` or a loopback, private or link-local address (IPv6 unique-local included). Another address, or a name, is accepted only with `klipper.allow_non_local` on, and a name is then looked up while the file is read. Unspecified, multicast and broadcast addresses are never accepted. A refused host is reported and the default stays.

`klipper.response_wait_ms` MUST NOT be shorter than `klipper.busy_limit_s`: the two are times in different units, so the first number MUST be at least 1000 times the second. Otherwise the file is reported and both return to their defaults. A key that is not in the file counts with its default.

| `klipper.response_wait_ms` | `klipper.busy_limit_s` | Result |
| --- | --- | --- |
| 14460000 | 14400 | taken |
| 14400000 | 14400 | taken |
| 14399999 | 14400 | reported |
| 14400 | 14400 | reported |
| 61000 | 60 | taken |

Example:

```
# motion values
accel_x = 120
max_rate_z = 500
guard = on
pcb_drill_format = mils
cycle_dialect = linuxcnc
klipper.host = 192.168.0.50
```
