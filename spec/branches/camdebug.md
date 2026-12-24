# Branch `camdebug`, format 1.0

The clamps of a job. Program record `camdebug.json` (only `"schema": 1`).

`clamps.txt`: UTF-8, at most 1 MiB and 1000 clamps, one clamp per line as `X0,Y0,X1,Y1,HEIGHT` in millimetres. Blank lines and lines starting with `#` are ignored. All five are finite numbers, the box has an area (`X0 != X1`, `Y0 != Y1`) and `HEIGHT` is above 0. The text MUST be checked when it is read.
