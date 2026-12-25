# Branch `code`, format 1.0

The source code of the software and firmware of the product. The shared rules are in [`fabrication-common.md`](fabrication-common.md). Binaries are **not** here: they are in `firmware`, so that binaries can be handed over without sources. A file made for somebody who manufactures does not carry this branch unless the person marks it (chapter 10).

| File | Content |
| --- | --- |
| `code.json` | The record. |
| `src/<id>/...` | The source tree of the project `<id>`, byte for byte. |
| `inventory.cdx.json` | Inventory of the third party components and their licences (chapter 10.4). |

## code.json

Schema: `schemas/code.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `projects` | list, at most 1000 |
| `projects[].id` | identifier; the tree is `src/<id>/` |
| `projects[].name` | not empty |
| `projects[].components` | optional, reference designators of `pcb` that run this code |
| `projects[].revision` | optional `{vcs, commit, dirty}`; `dirty` true when the tree had changes that the commit does not hold |
| `projects[].build` | `toolchain` (list of `{name, version}`), `command` (text), `options?`, `dependencies?` (list of `{name, version, sha256?, url?}`) |

The command is information for a person or a build system. A program MUST NOT run it because it opened the file.

The name rules of chapter 1.2 apply to every file of the tree: a tree with a symbolic link, a reserved device name or a name that ends in a dot or a space cannot be stored as it is, and a writer MUST tell the person instead of renaming. A writer MUST leave out version control folders, build outputs and dependency folders.

A development kit whose licence does not allow redistribution is named in `dependencies`, not copied.
