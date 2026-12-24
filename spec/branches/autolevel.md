# Branch `autolevel`, format 1.0

Height maps of a table or fixture. Program record `autolevel.json` (only `"schema": 1`).

`heightmaps/<name>.txt`, at most 64 maps. `<name>.txt` is at most 64 characters of ASCII letters, digits, `.`, `_` and `-`, not starting with a dot.

```
levelling 1
grid <x0> <y0> <x1> <y1> <cols> <rows>
<row of cols values>
...
```

The first line is exactly `levelling 1`. The corners are finite numbers in millimetres with a finite width and height. Then `rows` lines (empty lines ignored), each of `cols` values separated by spaces: a height, or `-` for a point not measured. A height that is not finite is refused. A map MUST be checked again every time it is read.
