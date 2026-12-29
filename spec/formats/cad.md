# CAD project file (`cad/project.phoenixproj`)

This chapter defines the text file that PHOENIX-CAD keeps in the branch `cad`, and the layout of `docs/cad`. The same bytes are also used as a stand-alone `.phoenixproj` file.

Defaults quoted as "setting" come from the program's configuration files and can be changed by a user. A file that exceeds a reader's settings is refused by that reader.

## 1. Common notation

| Item | Rule |
| --- | --- |
| Line end | A single LF. Words are separated by one space. |
| Length (`nm`) | Signed whole number of nanometres, strictly within 2^40. |
| Angle (`ndeg`) | Signed whole number of nano-degrees, within 10^15. |
| Number (billionths) | Whole number of billionths, strictly within 10^15. |
| Canonical integer | No `+`, no leading zero, no `-0`. |
| Id | UUID version 7 in lower-case canonical text (36 characters). |
| Variable name | 1 to 64 bytes: an ASCII letter, then letters, digits or `_`. Not `and`, `or`, `not`, `true`, `false`, `deg`, `turn` or a length unit (`nm`, `um`, `mm`, `cm`, `m`, `in`, `mil`). |
| Sketch name | 1 to 64 bytes of ASCII letters, digits, `_`, `-`. |

## 2. Envelope

```
PHOENIX-CAD-PROJECT 1
domain <name> <critical|optional> <length>
<exactly length bytes>
domain ...
```

- The first line is `PHOENIX-CAD-PROJECT <version>`. The current version is `1`. A reader MUST refuse version 0 and any version above the one it knows.
- Each domain is the `domain` line, `length` bytes of data, and one LF that is not counted in `length`. The data may hold any bytes.
- `name` is 1 to 64 bytes of `a`-`z`, `0`-`9`, `_`, `-`. A name MUST NOT repeat. A file holds at most 1000 domains. A header with no domains is valid.
- A writer MUST write the domains in ascending byte order of their names. The reader does not require the order.
- A reader MUST refuse a truncated domain, a domain without its closing LF, a CR in a header line, or any other kind word.
- A reader MUST keep a domain it does not know byte for byte. If such a domain is `critical`, the project MUST be opened read-only.

(Informative: the window of PHOENIX-CAD refuses a project larger than its `mechanical.max_bytes` setting plus 1 MiB, 17 MiB by default.)

### 2.1 Domains

| Domain | Kind | Content | Section |
| --- | --- | --- | --- |
| `mechanical` | critical | Recipe of the enclosure | 4 |
| `mechanical-parameters` | critical | Older form: parameters only | 3 |
| `history` | critical | Feature graph | 7 |
| `sketch` | optional | Sketches | 5 |
| `units` | optional | Display unit of the project | 8 |
| `variants` | optional | Variants: lengths and steps | 9 |
| `variants-scalars` | optional | Variants: numbers and angles | 10 |
| `variable-links` | optional | Variables that follow a dimension | 11 |
| `drawing` | optional | Drawing sheet | 12 |

Which critical domains are understood depends on the program. (Informative: the window of PHOENIX-CAD up to 0.2.6 does not edit `history`, so it opens a project that has it read-only.)

Example:

```
PHOENIX-CAD-PROJECT 1
domain units optional 39
PHOENIX-CAD-UNITS 1
unit mm
decimals 3

```

## 3. Parameters and expressions

The text of `mechanical-parameters`, also used as the `[parameters]` section of `mechanical`:

```
parameters <1|2>
base <parameter> <nm>                    eight lines
variable <name> <nm>                     a length
variable <name> number <billionths>      only in "parameters 2"
variable <name> angle <ndeg>             only in "parameters 2"
param <parameter> value <nm>
param <parameter> variable <name>
param <parameter> expr <expression>
```

- The eight parameters, in writing order, are `inner_length`, `inner_width`, `inner_height`, `wall`, `floor`, `lid`, `edge_margin`, `min_web`. Each needs exactly one `base` line. `edge_margin` and `min_web` MUST NOT be negative; the other six MUST be positive. The outer sizes (`inner + 2 wall`, and `inner_height + floor + lid`) MUST stay in the length range.
- `parameters 2` is used exactly when at least one variable holds a number or an angle.
- A writer writes the `base` lines, then `variable` lines by name, then `param` lines in parameter order. A parameter with no `param` line keeps its base value. A parameter MUST NOT be defined twice, and definitions MUST NOT form a cycle.
- Numbers and angles of `variable` lines must be canonical integers. The reader also accepts non-canonical lengths, another order of lines and CRLF; a writer MUST NOT produce them.

### 3.1 Expressions

```
expression = or
or         = and { "or" and }
and        = not { "and" not }
not        = "not" not | comparison
comparison = sum [ ("<" | "<=" | ">" | ">=" | "==" | "!=") sum ]
sum        = term { ("+" | "-") term }
term       = unary { ("*" | "/") unary }
unary      = ("-" | "+") unary | power
power      = postfix [ "^" unary ]
postfix    = primary [ unit ]
primary    = number | "true" | "false" | name | call | "(" expression ")"
call       = function "(" [ expression { "," expression } ] ")"
```

Units: `nm um mm cm m in mil deg turn` (`in` is 25.4 mm, `mil` a thousandth of an inch, `turn` 360 degrees). Numbers use a decimal point and have at most 18 digits. Only ASCII is allowed.

Functions: `min max abs floor ceil round clamp sqrt hypot sin cos tan asin acos atan atan2 if`. `sqrt` accepts only exact squares.

Arithmetic is exact rational arithmetic. A length result is rounded to whole nanometres, half away from zero. `+` and `-` need equal kinds; `*` needs one plain number; `^` needs a number raised to a whole number.

A name resolves to a parameter, then a variable, then a constant of the program settings (screw and printer sizes, and the `[constants]` section). A file that uses constants therefore depends on the reader's settings.

Default limits: 512 characters, nesting depth 64, 10000 evaluation steps, exponent 64. A writer writes an expression with only the needed parentheses and one space around each binary operator.

## 4. Domain `mechanical`

It keeps the recipe of the enclosure, not the resulting geometry.

```
mechanical <version>
[parameters]
<section 3>
[steps]
tip <number of active steps>
step <flag> <name> <operation> <words...>
[board]                        optional
thickness <nm>
tallest <nm>                   optional
place <x> <y>                  optional
point <x> <y>                  three or more
hole <id> <name> <x> <y> <diameter>
```

The sections appear once, in this order. The domain ends with LF. `flag` is `1` for a suppressed step, else `0`. `tip` MUST NOT exceed the number of steps. A line outside this grammar makes the domain invalid. Step and board numbers MUST be canonical integers.

**Names** are one word: every byte other than an ASCII letter, digit, `.`, `_`, `-` is written `%XX` (capital hexadecimal). The empty name is `~`. A safe byte MUST NOT be escaped.

**Version** (1 to 8) MUST be exactly the lowest that holds the content, otherwise the domain is invalid:

| Version | Needed for |
| --- | --- |
| 1 | every step not listed below |
| 2 | `extrude`, `pocket`, `remove-feature` |
| 3 | `add-pattern`, `remove-pattern`, `add-fins`, `remove-fins` |
| 4 | `add-part`, `remove-part` |
| 5 | `add-mate` (`stack`, `gap`, `align`), `remove-mate` |
| 6 | the other mates, `add-turned`, `remove-turned`, `add-swept`, `remove-swept` |
| 7 | a variable that holds a number or an angle |
| 8 | `extrude` or `pocket` of some of the outlines of a sketch (`only=`) |

A reader MUST NOT read or overwrite a version above the one it knows.

### 4.1 Operations

| Operation | Words that follow |
| --- | --- |
| `add-hole`, `replace-hole` | `<id>` hole |
| `remove-hole` | `<id>` |
| `set-params` | the eight parameters in order, each `<parameter>=<nm>` |
| `set-edging` | three treatments: vertical edges, lid edges, floor edges |
| `add-post`, `replace-post` | `<id>` post |
| `remove-post` | `<id>` |
| `set-lid` | `none`, or `<fixing> <screw name> <hole diameter> <shape> <clearance> <lip>` |
| `extrude` | `<id> <sketch> <height>`, and since version 8 an optional `only=` word |
| `pocket` | `<id> <sketch> <depth\|through>`, and since version 8 an optional `only=` word |
| `remove-feature` | `<id>` |
| `add-pattern` | `<id> hole` hole `<layout>`, or `<id> post` post `<layout>` |
| `remove-pattern` | `<id>` |
| `add-fins` | `<id> <name> <face> <u\|v> <count> <thickness> <height> <pitch> <first> <start> <length>` |
| `remove-fins` | `<id>` |
| `add-part` | `<id> <name> <library> <part name> <kind> <material> <values> <x> <y> <z> <orientation> <cut\|->` |
| `remove-part` | `<id>` |
| `add-mate` | `<id> <fixed part id> <placed part id>` mate |
| `remove-mate` | `<id>` |
| `add-turned` | `<id> <name> <sketch> <x\|y> <angle ndeg> <x> <y> <z> <material>` |
| `remove-turned` | `<id>` |
| `add-swept` | `<id> <name> <profile sketch> <path sketch> <x> <y> <z> <material>` |
| `remove-swept` | `<id>` |

`only=e1,e4` names the outlines of the sketch that count, by the names of their elements (section 6), in rising order and each once. Without the word every outline counts. A word with no name, out of order or with a name twice makes the domain invalid.

| Item | Form |
| --- | --- |
| hole | `<name> <face> <u> <v> <diameter> <shape>` |
| face | `front`, `back`, `left`, `right`, `top`, `bottom` |
| shape | `plain`, `countersunk:<head>`, `counterbored:<head>:<depth>`, `rectangular:<height>`, `oval:<length>:<u\|v>` |
| treatment | `sharp`, `round:<size>`, `chamfer:<size>` |
| post | `<name> <board hole id\|-> <x> <y> <outer diameter> <height> <insert\|self-tapping> <bore diameter> <bore depth> <none\|foot:<diameter>:<height>>` |
| fixing | `posts`, `corners:<inset>`, `auto:<inset>` |
| lip | `nolip`, `lip:<thickness>:<depth>` |
| layout | `linear:<du>:<dv>:<count>` or `circular:<cu>:<cv>:<ndeg>:<count>`; count at most 1000000 (setting `pattern.max_count`, 256) |

`<name>`, `<screw name>` and turned or swept `<material>` are escaped names. In `add-part`, the library, part name, kind and material are written as plain words.

Part values by kind: `profile`: width, height, wall, usual cut, longest cut. `screw`: metric, diameter, length, head (`cylinder`, `countersunk`, `hex`), head diameter, head height. `bracket`: leg a, leg b, width, thickness, hole diameter. `orientation` is `<+x|-x|+y|-y|+z|-z>/<0..3>`. `cut` is `-` when absent.

| Mate | Version |
| --- | --- |
| `stack` | 5 |
| `gap <+x..-z> <distance>` | 5 |
| `align <x\|y\|z> <min\|max\|center>` | 5 |
| `offset <x\|y\|z> <signed distance>` | 6 |
| `symmetric <x\|y\|z> <signed plane>` | 6 |
| `turn <0..3>` | 6 |
| `inset <x\|y\|z> <min\|max> <signed distance>` | 6 |
| `proportion <x\|y\|z> <thousandths>` | 6 |
| `overlap <+x..-z> <distance>` | 6 |
| `tangent <+x..-z>` | 6 |
| `angle <x\|y\|z> <0..3>` | 6 |

A step that cannot be applied to the box stays in the file and is reported when the box is built.

### 4.2 Board section

Coordinates are those of the board seen from the component side. `thickness` MUST be positive and come first, then `tallest`, `place`, all `point` lines and all `hole` lines. Hole ids MUST be unique and diameters positive.

### 4.3 Limits (settings)

Domain 16 MiB; 10000 steps; names 256 bytes before escaping; 10000 outline points; 1000 board holes.

### 4.4 Older domain

A project that has only `mechanical-parameters` is read as a recipe with no steps and no board. When `mechanical` is written, `mechanical-parameters` is removed. When both exist, `mechanical` counts.

```
mechanical 1
[parameters]
parameters 1
base inner_length 100000000
base inner_width 60000000
base inner_height 30000000
base wall 2000000
base floor 2000000
base lid 3000000
base edge_margin 3000000
base min_web 2000000
[steps]
tip 1
step 0 cable add-hole 0190b3c2-0000-7000-8000-000000000001 cable front 20000000 10000000 6000000 plain
```

## 5. Domain `sketch`

```
sketch 1
[sketch]
<one sketch>
[sketch]
<next sketch>
```

Sketches are ordered by name, and names are unique. Each sketch MUST be in the exact canonical form of section 6 (no comments or blank lines). A project with no sketch has no domain. A reader MUST NOT read or overwrite a higher domain version. A project whose sketches cannot be read opens read-only.

Limits (settings): 64 sketches, 500 elements and 1000 constraints per sketch, 1 MiB per sketch.

## 6. Sketch text

```
phoenix-sketch <1..5>
name <sketch name>
plane <face> <u0> <v0> <offset>
next <next element number> <next constraint number>
e<n> <element> [construction]
c<n> <on|off|ref|refoff> <constraint> [ = <expression>]
```

Elements are written before constraints, each group in the order it was added. Numbers `<n>` start at 1, are unique and are below the `next` counters. Lengths are `nm`, angles `ndeg`.

| Element | Words | Rules |
| --- | --- | --- |
| `point` | `x y` | |
| `line` | `eA eB` | two different points |
| `circle` | `eCentre radius` | radius positive |
| `arc` | `eCentre eStart eEnd` | |
| `ellipse` | `eCentre eAxisEnd semiMinor` | version 4; different points, positive |
| `spline` | `e e e e` | version 4; four different control points |

Referenced elements MUST be points that appear earlier.

`off` is a disabled constraint. `ref` and `refoff` are reference dimensions (version 3); they take no expression.

In the table, P is a point, L a line, C a circle or arc, E an ellipse, S a spline. References within one constraint are normally distinct.

| Constraint | Arguments | Version |
| --- | --- | --- |
| `coincident`, `horizontal_points`, `vertical_points` | P P | 1 |
| `point_on_object` | P, L/C/E/S | 1 |
| `horizontal`, `vertical` | L | 1 |
| `parallel`, `perpendicular` | L L | 1 |
| `tangent` | two of L/C/E/S; not L L; not two of E/S | 1 (5 with E or S) |
| `equal` | L L, C C, or E E | 1 (5 with E) |
| `midpoint` | P L | 1 |
| `collinear_points` | P P P | 1 |
| `equal_distance` | P P P P | 1 |
| `equidistant` | P, P P | 1 |
| `equal_angle` | L L L L | 1 |
| `bisector` | L (bisector), L L | 1 |
| `proportional` | two L or two C, then two whole numbers 1 to 1000 | 1 |
| `symmetric_line` | P P, L (axis) | 1 |
| `symmetric_point` | P P, P (centre) | 1 |
| `fixed` | P x y | 1 |
| `distance` | P P value (positive) | 1 |
| `distance_x`, `distance_y` | P P value (signed) | 1 |
| `length` | L value (positive) | 1 |
| `radius`, `diameter` | C value (positive) | 1 |
| `angle` | L L `ndeg` | 1 |
| `collinear` | L L | 2 |
| `concentric` | two of C/E | 2 (5 with E) |
| `symmetric_lines` | L L, L (axis) | 2 |
| `symmetric_circles` | C C or E E, L (axis) | 2 (5 with E) |
| `point_line_distance` | P L value (positive) | 2 |
| `line_angle` | L `ndeg` | 2 |
| `equal_semi_axis` | E E | 5 |
| `semi_axis_1`, `semi_axis_2` | E value (positive) | 5 |

Only `distance`, `distance_x`, `distance_y`, `length`, `radius`, `diameter`, `angle`, `point_line_distance`, `line_angle`, `semi_axis_1` and `semi_axis_2` may carry an expression (one line, at most 512 characters).

The header version is the lowest that applies, checked in this order: 5 (a version 5 use above), 4 (an ellipse or spline), 3 (a reference dimension), 2 (a version 2 constraint), 1.

```
phoenix-sketch 1
name plate
plane top 0 0 0
next 4 3
e1 point 0 0
e2 point 40000000 0
e3 line e1 e2
c1 on horizontal e3
c2 on length e3 40000000 = width / 2
```

The stand-alone `.phoenixsketch` file uses the same text; its reader also ignores blank lines and lines that start with `#`.

## 7. Domain `history`

```
history <1|2>
tip <id>                                   optional, first
parameter <id> <name> <expression>
feature <id> <operation> <name>
input <id>
param <key> <expression>
suppressed 1
attr <key> <value>                         version 2
x-<anything>
```

The text MUST be canonical and end with LF; a reader refuses anything else. Nodes are ordered by id. Within a feature: `input` lines in input order, `param` lines sorted by key, `suppressed 1`, `attr` lines sorted by key, then `x-` lines. A parameter node has only `attr` and `x-` lines. The version is 2 exactly when some node has an attribute.

Node names follow the variable name rule and are unique. Inputs and the tip MUST be features. The graph MUST NOT have a cycle. A feature has exactly the keys of its operation:

| Operation | Inputs | Keys |
| --- | --- | --- |
| `box` | 0 | `x y z sx sy sz` |
| `move` | 1 | `dx dy dz` |
| `array` | 1 | `count dx dy dz` (count 1 to 1000, setting) |
| `union`, `difference`, `intersection` | 2 | none |
| `mirror` | 1 | `axis at` |
| `rotate` | 1 | `axis quarters cx cy cz` |
| `turn` | 1 | `axis angle cx cy cz` |
| `grow`, `shrink`, `shell` | 1 | `by` |
| `thread` | 0 | `axis x y z diameter pitch length` |
| `threadhole` | 1 | same as `thread` |

`axis` is 0, 1 or 2 (x, y, z). `x-` lines MUST be kept in place.

Attributes: key 1 to 64 printable ASCII without space; value 1 to 1000 characters on one line with no outer spaces; at most 256 per node. Limits (settings): 2000 nodes, 1 MiB, 8 `x-` lines per node of 512 bytes each.

## 8. Domain `units`

```
PHOENIX-CAD-UNITS 1
unit <nm|um|mm|cm|m|in|mil>
decimals <0..12>
```

Exactly three lines. The reader also accepts the micro sign spelling of `um` and leading zeros in `decimals`; a writer MUST NOT produce them. An unreadable domain is ignored: the program shows its own units.

## 9. Domain `variants`

```
PHOENIX-CAD-VARIANTS <1|2|3>
variant <name>
set <variable> <nm>
off <step key>            version 2 and 3
on <step key>             version 2 and 3
number <variable> <n>     version 3, read only
angle <variable> <ndeg>   version 3, read only
```

Variants are written by name, their `set` lines by variable and then their `off`/`on` lines by key. Version 2 is written when any variant switches a step, else 1. A writer MUST NOT write version 3. A variant MUST hold at least one line and MUST NOT repeat a name, variable or key. The reader does not check the order.

A step key is `<operation>:<id>`, or `<operation>` for an operation without an id, followed by `@2`, `@3` and so on for repeats. It is 1 to 128 ASCII letters, digits, `-`, `:` or `@`.

Limits (settings): 64 variants; 256 values and 256 steps per variant. A project whose variants cannot be read opens read-only and neither variant domain is overwritten.

## 10. Domain `variants-scalars`

```
PHOENIX-CAD-VARIANT-SCALARS 1
variant <name> <anchor>
number <variable> <billionths>
angle <variable> <ndeg>
```

Variants are in strictly ascending name order, and the values of each in strictly ascending variable order. Numbers are canonical. A line is at most 512 bytes. A variant with no value line is invalid.

`anchor` is `-` if the variant has nothing in `variants`. Otherwise it is the 64-bit FNV-1a hash, in 16 lower-case hexadecimal digits, of the variant's canonical block in `variants` (its `variant` line, `set` lines and `off`/`on` lines, each with LF).

On reading, the two domains are joined by name. A different anchor means another program edited the variant; the values still apply and the variant is reported. An entry with a hash anchor and no variant in `variants` is dropped and reported. If a variable is in both (version 3), the value in `variants` wins.

## 11. Domain `variable-links`

```
PHOENIX-CAD-LINKS 1
follow <variable> <sketch> <constraint number>
```

One line per variable, written in variable order; at most 1024. The constraint number has no `c` prefix. The named constraint is expected to be a reference dimension that measures a length; a link that no longer resolves is kept and shown as broken.

```
PHOENIX-CAD-LINKS 1
follow width plate 3
```

## 12. Domain `drawing`

The text MUST be canonical (the reader writes it again and compares) and end with LF. The first line is `drawing 2` when the sheet has a note, a tolerance stack, a broken view or a part attribute; otherwise `drawing 1`.

Records appear in this order; optional lines are in brackets:

```
format <name>
orientation <landscape|portrait>
scale <auto|n:d>
projection <third|first>
nextitem <n>
[nextrevision <n>]                  only when not 1
[titleblock <name>]
[linegroup <um>]
[field <key> <text>]*               by key
[layer <NAME> <visible|locked|color|width> <value>]*
item <node id> <number>             by node id

part <node id>                      by node id
[material <text>]
[description <text>]
[attr <key> <value>]*               by key

revision <number>
[date <text>]
description <text>
[author <text>]

view <id> <front|top|right|iso|sketch> <name>
source <tip | node <id> | sketch <name>>
[at <x um> <y um>]
[scale <n:d>]
hidden <0|1>
[section <parent view id> <label> <position nm>]
  [half <nm>]
  [cutstep <from nm> <position nm>]*
[detail <parent view id> <label> circle <u> <v> <radius>]
[detail <parent view id> <label> rect <u> <v> <width> <height>]
[hatch <material>]
[break <u|v> <from nm> <to nm>]

dim <id> <linear|radius|diameter|angle|cumulative|chain|ordinate> <name>
ref face <node id> <x|y|z> <min|max>          or
ref element <number> <sketch name>
view <view id>
[offset <um>]
[step <um>]
[tol class <class>  |  tol dev <upper nm> <lower nm>]
layer <NAME>

balloon <id> <name>
part <node id>
at <x um> <y um>
to <x um> <y um>

note <id> <text>
anchor view <view id> <u nm> <v nm>           or
anchor face <view id> <node id> <x|y|z> <min|max>
at <x um> <y um>
[centre 1]
[symbol roughness <any|required|prohibited>]
[symbol weld <kind> <arrow|other> <0|1> <0|1>]     all round, on site
[both 1]                                           weld
[contour <flush|convex|concave>]                   weld
[tail <text>]                                      weld
[lay <parallel|perpendicular|crossed|multi|circular|radial|particulate>]   roughness
[around 1]                                         roughness
[allowance <text>]                                 roughness
layer <NAME>

stack <id> <name>
link <+|-> <dimension id>                    1 to 32
[required <min nm|-> <max nm|->]
```

Layer attributes of one layer are written in the order `visible`, `locked` (`0|1`), `color` (six lower-case hexadecimal digits), `width` (10 to 5000 um). Weld kinds are `fillet square v u bevel j spot seam plug back`.

Lines that start with `x-` belong to the record before them (or to the head) and MUST be kept; they are written last in that record. Any other unknown line makes the domain invalid.

Rules:

- A text or name is one line with no outer spaces and no control character, at most 80 characters (notes 200; settings).
- `format`, `titleblock`, `linegroup` and layer names MUST exist in the settings. Default formats are `A0` to `A4`; default layers are `OUTLINE HIDDEN CENTER DIMENSION TEXT BALLOON FRAME SECTION HATCH DETAIL BREAK NOTE`.
- A scale part is 1 to 1000. Field keys are 1 to 24 letters, digits, `_`, `-`.
- Item numbers are unique, from 1, and below `nextitem`. Revision numbers ascend and are below `nextrevision` (at most 16).
- Ids of views, dimensions, balloons and notes are unique among themselves.
- A view is `sketch` exactly when its source is a sketch.
- A section or break needs a `front`, `top` or `right` view of a solid. A view is not both section and detail; a section or detail is not broken; only a section is hatched. Labels are 1 to 3 capitals or digits and unique. A detail's parent comes earlier, has the same kind and is not broken. At most 15 `cutstep` lines, with ascending `from`; `half` excludes `cutstep`. A break is longer than the break gap (20 mm, setting).
- References per dimension: `linear`, `angle` 2; `radius`, `diameter` 1; `cumulative`, `chain`, `ordinate` 3 to 16. `offset` is within 1000000 um; `step` is 1000 to 200000 um.
- A tolerance is not allowed on `angle`. `dev` values are within 10 mm and upper is not below lower. `class` is an ISO 286 class, or `hole/shaft`.
- A note has `centre` or a symbol, not both.
- Positions of balloons and notes are within 100 m; nanometre positions of sections, details and anchors within 1 km.

Limits (settings): 262144 bytes, 16 views, 500 dimensions, 500 balloons, 500 parts, 200 notes, 200 stacks, 8 `x-` lines per record of 512 bytes.

## 13. Branch `docs/cad`

`docs/cad` holds documents about the enclosure and their `index.json` (chapter 3, section 3.2). The index lists each document with its path, kind and title, sorted by path. PHOENIX-CAD writes `report.txt` and `bill.txt` there and keeps documents it did not write.

The format check is that of every branch (`../branches/common-rules.md`): every 1.x is read. PHOENIX-CAD up to 0.2.6 takes only `1.0` (chapter 8.2), so neither branch may be raised to 1.1 while those versions are in use.

## 14. Limits every reader accepts

Most limits of this document are settings of a program. So that two programs open the same files, a reader MUST accept a project within the default values written here, and a writer SHOULD tell the person when a project goes above one of them. A reader that refuses a project for a limit MUST name the limit.
