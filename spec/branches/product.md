# Branch `product`, format 1.0

The finished product: variants, labels, packaging, manuals, declarations and support. The shared rules are in [`fabrication-common.md`](fabrication-common.md).

| File | Content |
| --- | --- |
| `product.json` | The record. |
| `labels/...`, `packaging/...`, `declarations/...` | The files the record names. |

## product.json

Schema: `schemas/product.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `variants` | list of `{id, name, sku?}`; `name` a text by language |
| `labels` | optional list of `{id, file, variant?}`; `variant` one of `variants` (`015`) |
| `packaging` | optional list of `{id, file, variant?}` |
| `manuals` | optional list of `{lang?, path?, url?}` with exactly one of `path` (a file of `docs/`, full name; `028` when it is not there, chapter 10.8) and `url` (`http` or `https`) |
| `declarations` | optional list of `{kind, file, standard?}` |
| `spares` | optional list of `{part_number, name}` |
| `support` | optional `{url}` |

`file` names a file of this branch (`015`). A declaration is a document that somebody signed outside; holding it in the project proves nothing about the product.
