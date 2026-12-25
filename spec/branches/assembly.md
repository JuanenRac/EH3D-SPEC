# Branch `assembly`, format 1.0

The mechanical and final assembly. What is placed on the board by a machine stays in `pnp`. The shared rules are in [`fabrication-common.md`](fabrication-common.md).

| File | Content |
| --- | --- |
| `assembly.json` | The record. |
| `media/...` | Pictures and videos of the steps. |

## assembly.json

Schema: `schemas/assembly.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `parts` | list of `{id, name, quantity, manufacturer?, part_number?, file?}`; `quantity` an integer from 1; `file` a file of this branch |
| `steps` | list, in the order in which they are done |
| `steps[].id` | identifier |
| `steps[].title` | a text by language (chapter 3) |
| `steps[].text` | optional, a text by language |
| `steps[].parts` | optional, list of `{id, quantity}`; `id` one of `parts` (`015`) |
| `steps[].media` | optional, files under `media/` (`015` when one is not there) |
| `steps[].torque_nm` | optional, tightening torque in newton metres, from 0 |
| `steps[].adhesive` | optional, text |

A video above 256 MiB does not fit (`fabrication-common.md`).
