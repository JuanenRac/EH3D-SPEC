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
| `schema` | integer | Version of the record. 1, written without a point or an exponent (`1.0` is `015`). Absent means 1. A greater value is refused (`013`). |
| `format_version` | string `major.minor.patch` | Version of the file format. A writer of this specification writes `1.2.0` in a new project and MUST NOT lower the number of an existing one; it SHOULD leave it as it is, because a reader never needs it to know what the file holds. Missing or unreadable is `015`; a major other than 1 is refused (`013`). Any minor and patch of major 1 MUST be read. |
| `container_version` | string `major.minor` | Version of the container rules. `1.0`. A major other than 1, or unreadable, is refused (`013`). |
| `id` | string | Identifier of the project, 1 to 128 characters (Unicode code points); an empty or longer one is `015`. A new project gets a UUID version 7 (2.6). |
| `name` | string | Name of the project; an empty one is `015`. |
| `units` | string | Units of the project. The suite writes `millimetres`. |
| `created`, `modified` | string, optional | Written by the caller, RFC 3339 recommended. The library reads no clock. |
| `branches` | array | One entry per branch that is not an extension: `id`, `app`, `format`, `app_version`, `content_hash`. Always there, an empty list when there is no branch; absent or not a list is `015`. |
| `seal` | object, optional | `{by, at, reason?}`. The project is read-only (`020`). |
| `signature` | object, optional | `{algorithm, key_id, value}` (chapter 4). |

Since 1.1 an item of `branches` MAY have `record_hash` (chapter 4.6), and `branch.json` MAY have `project_id`. Since 1.2 `project.json` MAY have `extensions` (chapter 4.7).

Optional members that are unset MUST be left out; a reader MUST accept `null` for them. Lists and texts in several languages are different: an optional one that is unset is left out, and `null` in its place is `015` (`depends`, `uses`, `title`, `description`, `text`, the lists of chapter 3). The one exception is `extensions` (4.7), where `null` is read as absent.

In every record of this specification a `schema` member is written without a point or an exponent: `1.0` makes the record invalid. Each number of a version (`format_version`, `container_version`, the `format` of a branch or of a reference) has 1 to 9 ASCII digits; another form is treated as unreadable, with the code of that member.

A member of a record whose name does not start with `x-` is reserved for this specification. A program that adds one of its own SHOULD call it `x-<name>`, so that a later version cannot give it another meaning.

 A reader MUST accept members it does not know and a writer MUST keep them, also those inside `seal`, `signature`, `encryption`, `depends` and the index of branches.

The index MUST state every non-extension branch of the file and no other (`015`), with the same `app`, `format` and `app_version` as its `branch.json` (`015`) and the hash of its files (`016`).

## 2.3 branch.json

Schema: `schemas/branch.schema.json`.

| Field | Type | Rule |
| --- | --- | --- |
| `schema` | integer | 1. A greater value is reported `024` for the branch; 0 is `015`. |
| `branch` | string | MUST equal the folder (`015`). |
| `app` | string | Program that wrote the branch, not empty (`015`). The suite uses the branch identifier. |
| `format` | string `major.minor` | Format of the content of the branch (`015` if not of this form). A program handles every minor of the major it knows; another major is `024` for that branch. |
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

Every reader MUST verify it before using the content of any entry, also a reader that reads only a part of the file or only shows it. A program that only displays MAY offer to show a file that fails, after a clear warning, and MUST NOT write it or hand its content to a machine.

Integrity detects damage. It does not prove who wrote a file.

## 2.5 Content hashes

The **content hash of a set of files** is the SHA-256 of the canonical JSON (without the trailing line feed) of the array `[[name, size, sha256], ...]`, sorted by the bytes of the names.

* **Branch hash:** all files of the branch except `branch.json`, with names relative to the branch folder.
* **Project content hash:** all entries except those under `audit/` and `integrity.json`, with full names.

## 2.6 Identities

* A program that creates a project MUST give it a UUID version 7 (RFC 9562) in lower-case hyphenated form as `id`.
* A reader MUST treat `id` as an opaque string: projects made earlier have other identifiers, which stay as they are. A writer MUST NOT change the `id` of an existing project.
* Identifiers of objects inside a branch are defined by the chapter of the branch. The shared object identifier of the suite is a UUID version 7 in lower-case hyphenated form.
* An attachment is identified by the SHA-256 of its content, and a link by that of the document it points to (chapter 3.4).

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

When `hash` differs from the current branch hash of the source, the derived branch is **out of date**: finding `019`, a warning. A reader MUST NOT refuse the file for it and MUST NOT change anything on its own.

## 2.8 Permissions and writing

1. A program writes its own branch, `docs/<its name>` and the branches that chapter 7.1 gives it. `common`, `docs/project` and `attachments` are shared: any program writes them, whoever wrote them before, and `app` becomes its name. A write to a branch of another program MUST be refused (`017`), and so MUST the creation of a branch, or of its `docs/`, that chapter 7.1 gives to another program.
2. A writer MUST NOT change the bytes of any entry it does not own. It copies them through.
3. A writer MUST NOT write a sealed project or branch (`020`), nor a branch whose `format` has another major than the one it handles (`024`), nor over a file that changed since it was read (`025`). A writer of an older minor that rewrites a branch of a newer minor MUST keep the newer number.
4. A writer MUST replace the file in one step (temporary file, then rename) (`014` when that fails), and SHOULD verify the new file before replacing.
5. A writer that changes a branch MUST drop the project signature, and MUST drop the branch signature unless it signs again. It SHOULD tell the person.
6. A writer MUST keep unknown members of records, at any depth, and unknown files of a branch it rewrites. That includes the unknown members of the item of a branch in the index when the branch is written.
7. A writer MUST remove a reference to a branch that is no longer in the file, and SHOULD remove a reference when all the files it names are gone. The record of the branch that held the reference changes, so its signature goes with rule 5. This is the one change a program makes to the record of a branch it does not own; the files of that branch stay. An encrypted branch is no exception, because its record is in clear. When the branch that holds the reference is sealed, or its record has a newer `schema`, the removal MUST be refused (`020`, `024`): the person unseals it or removes it first.
8. The removal of a branch that is not in the file MUST be refused (`015`) and MUST NOT change the project.
9. `branch.json` is written by these rules only: a program that is handed one as a file of a branch MUST refuse it (`015`).

The cases of `vectors/writing.json` show these rules (chapter 11.3).

## 2.9 Audit log

`audit/log.jsonl` is optional and at most 64 MiB (chapter 5). It holds one canonical JSON object per line, for example `{"action":"save","app":"cad","app_version":"0.1.0","at":"...","branch":"cad"}` or `{"action":"sign","at":"...","branch":"cad","key":"ed25519:..."}`. It is listed in `integrity.json` and left out of the content hash. It is a history, not evidence: anybody who can rewrite the file can rewrite it.
