# Branch `test`, format 1.0

The test plan of the factory, written with the design. What was measured is in `production`. The shared rules are in [`fabrication-common.md`](fabrication-common.md).

| File | Content |
| --- | --- |
| `test.json` | The plan. |
| `fixtures/...` | Drawings and data of the test fixtures. |

## test.json

Schema: `schemas/test.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `plan` | `{id, version}`; `version` an integer from 1, raised whenever a step or a limit changes |
| `instruments` | optional, list of `{id, name}` |
| `steps` | list, in the order in which they are done |
| `steps[].id` | identifier |
| `steps[].title` | a text by language |
| `steps[].kind` | `measure`, `check`, `visual`, `program`; open word |
| `steps[].instrument` | optional, one of `instruments` (`015`) |
| `steps[].unit` | optional, text |
| `steps[].min`, `steps[].max` | optional numbers; when both are there `min` is not above `max` (`015`) |
| `steps[].expected` | optional, text |
| `steps[].required` | optional boolean, true when left out |
| `steps[].firmware` | optional `{target, image}` of the `firmware` branch used as test firmware |

A unit passes when every required step passes. A required step that was not done, or of a `kind` the program does not know, is not passed.

Limits of a test are not limits of a machine: nothing here lets a program apply a voltage, a current or a movement without the limits of the person who runs it.
