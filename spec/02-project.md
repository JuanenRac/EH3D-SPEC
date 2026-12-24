# 2. The project: records, integrity, identities, branches, references

## 2.1 Entries

| Entry | Meaning |
| --- | --- |
| `project.json` | The index of the project. Required (`009`). |
| `integrity.json` | SHA-256 and size of every other entry. Required (`010`). |
| `<branch>/branch.json` | The record of a branch. Required for every branch except extensions. |
| `<branch>/...` | The files of a branch. |
| `docs/<name>/...` | A documentation branch. |
| `audit/...` | The optional audit log. Not a branch. |
| `x-<name>/...` | An extension branch of somebody else. Kept, not interpreted. |

A **branch identifier** is a segment, or `docs/` followed by a segment. A segment is 1 to 32 characters of `a-z`, `0-9` and `-`, starting and ending with a letter or a digit. `docs` and `audit` alone are not branch identifiers. Any other entry, including a file at the top level other than the two records and a file directly under `docs/`, is refused (`009`).

The set of names is open: a reader MUST accept a branch it does not know, and a writer MUST keep its files byte for byte.

## 2.2 project.json

Schema: `schemas/project.schema.json`.

| Field | Type | Rule |
| --- | --- | --- |
| `schema` | integer | Version of the record. 1. Absent means 1. A greater value is refused (`013`). |
| `format_version` | string `major.minor.patch` | Version of the file format. MUST be `1.0.0` for this specification. Missing or unreadable is `015`; a major other than 1 or a minor above 0 is refused (`013`). |
| `container_version` | string `major.minor` | Version of the container rules. `1.0`. A major other than 1, or unreadable, is refused (`013`). |
| `id` | string | Identifier of the project, 1 to 128 characters. |
| `name` | string | Name of the project, not empty. |
| `units` | string | Units of the project. The suite writes `millimetres`. |
| `created`, `modified` | string, optional | Written by the caller, RFC 3339 recommended. The library reads no clock. |
| `branches` | array | One entry per branch that is not an extension: `id`, `app`, `format`, `app_version`, `content_hash`. |
| `seal` | object, optional | `{by, at, reason?}`. The project is read-only (`020`). |
| `signature` | object, optional | `{algorithm, key_id, value}` (chapter 4). |

Optional members that are unset MUST be left out; a reader MUST accept `null` for them. A reader MUST accept members it does not know and a writer MUST keep them.

The index MUST state every non-extension branch of the file and no other (`015`), with the same `app`, `format` and `app_version` as its `branch.json` (`015`) and the hash of its files (`016`).

## 2.3 branch.json

Schema: `schemas/branch.schema.json`.

| Field | Type | Rule |
| --- | --- | --- |
| `schema` | integer | 1. A greater value is reported `024` for the branch; 0 is `015`. |
| `branch` | string | MUST equal the folder (`015`). |
| `app` | string | Program that wrote the branch, not empty (`015`). The suite uses the branch identifier. |
| `format` | string `major.minor` | Format of the content of the branch (`015` if not of this form). |
| `app_version` | string | Version of the program, not empty (`015`). |
| `content_hash` | string | 64 lower-case hexadecimal digits (`015`), see 2.5 (`016`). |
| `depends` | array, left out when empty | References to other branches (2.7). |
| `seal` | object, optional | The branch is read-only (`020`). |
| `signature` | object, optional | Chapter 4. |
| `encryption` | object, optional | Chapter 4. |

A `branch.json` that is missing or cannot be read does not refuse the file: it is the finding `015` for that branch, the other branches stay usable, and a writer MUST NOT rewrite that branch.

## 2.4 integrity.json

Schema: `schemas/integrity.schema.json`.

```json
{"algorithm":"sha256","files":{"pcb/branch.json":{"sha256":"<64 hex>","size":213}}}
```

It MUST list every entry except itself, with the size and SHA-256 of its uncompressed bytes. A reader MUST refuse (`010`) a file when the record is missing or invalid, the algorithm is not `sha256`, a listed entry is missing, the record lists itself, a size or hash differs, or an entry is not listed. `project.json` MUST be present (`009`).

Integrity detects damage. It does not prove who wrote a file.

## 2.5 Content hashes

The **content hash of a set of files** is the SHA-256 of the canonical JSON (without the trailing line feed) of the array `[[name, size, sha256], ...]`, sorted by the bytes of the names.

* **Branch hash:** all files of the branch except `branch.json`, with names relative to the branch folder.
* **Project content hash:** all entries except those under `audit/` and `integrity.json`, with full names.

## 2.6 Identities

* The project `id` is a string. A new project SHOULD use a random UUID (version 4 shape) or a time-ordered UUID (version 7, RFC 9562). A reader MUST treat it as an opaque string.
* Identifiers of objects inside a branch are defined by the chapter of the branch. The shared object identifier of the suite is a UUID version 7 in lower-case hyphenated form.
* An attachment is identified by the SHA-256 of its content (chapter 3).

## 2.7 References between branches

Each member of `depends`:

| Field | Meaning |
| --- | --- |
| `branch` | Another branch of the same file (`018` if invalid, itself or absent). |
| `hash` | Branch hash of the source when the data was derived (`018` if malformed). |
| `format` | Format of the source, `major.minor` (`018`). |
| `artifact` | Kind of thing taken, not empty (`018`); registry in chapter 7. |
| `artifact_version` | Integer version of that artifact. |
| `uses` | Optional list of the files of this branch that came from the source. |

When `hash` differs from the current branch hash of the source, the derived branch is **out of date**: finding `019`, the only warning. A reader MUST NOT refuse the file for it and MUST NOT change anything on its own.

## 2.8 Permissions and writing

1. A program writes its own branch and `docs/<its name>`. `common`, `docs/project` and `attachments` are shared. A write to a branch of another program MUST be refused (`017`).
2. A writer MUST NOT change the bytes of any entry it does not own. It copies them through.
3. A writer MUST NOT write a sealed project or branch (`020`), nor a branch whose `format` it does not handle (`024`), nor over a file that changed since it was read (`025`).
4. A writer MUST replace the file in one step (temporary file, then rename) (`014` when that fails), and SHOULD verify the new file before replacing.
5. A writer that changes a branch MUST drop the project signature, and MUST drop the branch signature unless it signs again. It SHOULD tell the person.
6. A writer MUST keep unknown members of records and unknown files of a branch it rewrites.
7. A writer MUST remove a reference to a branch that is no longer in the file, and SHOULD remove a reference when all the files it names are gone.

## 2.9 Audit log

`audit/log.jsonl` is optional. It holds one canonical JSON object per line, for example `{"action":"save","app":"cad","app_version":"0.1.0","at":"...","branch":"cad"}` or `{"action":"sign","at":"...","branch":"cad","key":"ed25519:..."}`. It is listed in `integrity.json` and left out of the content hash. It is a history, not evidence: anybody who can rewrite the file can rewrite it.
