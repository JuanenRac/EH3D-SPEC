# Branch `production`, format 1.0

What was made: lots, units, what was programmed, what was measured and what went wrong. It is written by whoever manufactures, who returns one `.eh3d` file per lot (chapter 10.6). The shared rules are in [`fabrication-common.md`](fabrication-common.md).

| File | Content |
| --- | --- |
| `lots/<lot>/lot.json` | The lot. |
| `lots/<lot>/units.jsonl` | One JSON object per line, one per unit. |
| `lots/<lot>/issues.jsonl` | Optional: one JSON object per line, one per non-conformity or repair. |
| `lots/<lot>/signature.json` | Optional: the signature of the lot. |

`<lot>` is a segment (chapter 2.1). There is no record for the branch as a whole: the lots are the folders, so that a lot can be added without changing another. A lot holds many units in one file, so that a large series does not use up the entries of the file.

## No personal data

`production` MUST NOT hold personal data: no names, addresses, telephone numbers, e-mail addresses or anything else that names a person, of the factory or of a customer.

* An operator and a station are **codes**: 1 to 16 characters of `A-Z`, `0-9`, `_` and `-`, starting with a letter or a digit (`015`). Who a code stands for is kept by the factory, outside the project.
* A `note` is a free text of at most 1000 characters (`015`), about the defect and not about a person. A program that takes a note MUST show, where it is typed, the warning not to put personal data in it.
* `serial` and `device_id` identify a unit, never its owner.

A format cannot prove that a text names nobody; the program that imports SHOULD show the notes to the person.

## lot.json

Schema: `schemas/production-lot.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `lot` | MUST equal the folder (`015`) |
| `project_id` | the `id` of the project the lot belongs to; MUST equal that of `project.json` (`015`) |
| `release` | optional, the `id` of the `common/release.json` the factory received |
| `prototype` | optional boolean |
| `quantity` | integer from 0, the number of units ordered |
| `started`, `finished` | optional, RFC 3339 recommended |
| `built_from` | optional: the branch hash of `pcb`, `pnp`, `manufacturing`, `firmware`, `test` as received, by branch identifier |

## units.jsonl

Schema of a line: `schemas/production-unit.schema.json`. A line ends with a line feed.

| Member | Rule |
| --- | --- |
| `serial` | not empty, at most 128 characters; once in the lot (`015`) |
| `result` | `pass`, `fail`, `rework`, `scrap`; open word, an unknown one is not a pass |
| `operator`, `station` | optional codes |
| `at` | optional time |
| `device_id` | optional public identifier read from the chip |
| `programmed` | optional list of `{target, image, sha256, verified}`: the SHA-256 that was written |
| `test` | optional `{plan, version, steps: [{id, pass, value?}]}`; `value` of a step with limits is a number, not a text |

A unit has one line. When it is repaired and tested again, the new results go after the old ones in `steps`, and the new images after the old ones in `programmed`: the last of each counts (chapter 10.8). `result` is the final one, and what was repaired goes in `issues.jsonl`.

## issues.jsonl

Schema of a line: `schemas/production-issue.schema.json`: `code` (required), `serial?`, `step?`, `action?` (`repair`, `scrap`, `use-as-is`, `return`; open word), `note?` (at most 1000 characters).

## Signature of a lot

The signature of the branch (chapter 4.1) covers the branch as it is in one file, and stops being valid when the owner adds the lot to the project next to others. `signature.json` signs **one lot** and stays valid wherever its files are copied unchanged:

```json
{"algorithm":"ed25519","key_id":"ed25519:<32 hex>","value":"<128 hex>"}
```

The message is the label `eh3d-lot-signature-v1`, a line feed, and the canonical JSON of `{"files":[[name,size,sha256],...],"lot":"<lot>","project_id":"<id>"}`: every file of the lot folder except `signature.json`, names relative to that folder, sorted by their bytes. The rules of chapter 4.1 for status and codes apply (`021`, `022`).

A key that identifies one person makes the signature personal data: the factory SHOULD sign with a key of the company or of the station.
