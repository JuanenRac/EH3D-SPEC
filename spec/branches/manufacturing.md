# Branch `manufacturing`, format 1.0

The manufacturing job that other programs make results from. Its `project.json` is the one of the `.eh3dproj` 1.0.0 package: the branch holds the entries of such a package (`project.json`, `layers/`, `toolpaths/`, `vision/`), without its `integrity.json`, byte for byte.

## manufacturing/project.json

Schema: `schemas/manufacturing-job.schema.json`. JSON, not required to be canonical.

| Member | Rule |
| --- | --- |
| `format_version` | `1.0.0` (required) |
| `id` | UUID (required); a new one is version 7 |
| `name` | not empty (required) |
| `created`, `modified` | RFC 3339 times, `modified` not before `created` (required) |
| `units` | `millimetres` (default) or `inches` |
| `zero_piece` | optional `{x, y, z}`, finite numbers |
| `layers` | list of `{path, kind, name}`; `path` under `layers/`; `kind`: `copper`, `solder_mask`, `silkscreen`, `paste`, `outline`, `drill`, `other` |
| `tools` | list of `{id, name, diameter_mm?}`, unique `id`, diameter above 0 |
| `toolpaths` | list of `{path, dialect, tool_id?}`; `path` under `toolpaths/`; `dialect`: `grbl`, `marlin`, `planet_cnc`, `hpgl`; `tool_id` one of `tools` |
| `fiducials` | list of `{name, x, y}` |
| `notes` | optional text |

Every `path` listed MUST be a file of the branch. A program that only needs the layers reads `layers`: at most 256 layers and 256 MiB of layer bytes.

## Older files

Early versions of SUITE-LAUNCHER wrote a shorter object (`name`, `layers`, `zero`) with a program record `manufacturing.json`. A writer MUST NOT write that shape. A reader SHOULD still take the layers of such a file.
