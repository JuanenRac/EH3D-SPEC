# 6. Versions and evolution

## 6.1 Four independent numbers

| Number | Where | This version |
| --- | --- | --- |
| Specification | this repository (`CHANGELOG.md`) | 1.2 |
| Format of the file | `format_version` | `1.2.0` |
| Container rules | `container_version` | `1.0` |
| Format of a branch | `branch.json` `format` | per branch, chapter 7 |

The record schema (`schema`) numbers each JSON record. The program version (`app_version`) says nothing about formats.

## 6.2 What a version may change

**Patch** (specification 1.0.x): wording, corrections, more test vectors, informative text. No change of any file or of any conforming behaviour.

**Minor** (1.x): only additions that an implementation of the previous version can live with:

* new optional members in records, and new keys in text files whose readers ignore what they do not know;
* new branch names, artifact names, attachment kinds, document kinds, words of `danger` and languages of texts: readers of version 1.0 ignore or keep what they do not know;
* new diagnostic codes; a new code for a file that a conforming writer of an earlier version could have made is a warning;
* new optional files in a branch;
* a new minor of a branch format or of the file format;
* since 1.1, a stricter reading: a reader may refuse or report a file that **no conforming writer of an earlier version produces** (chapter 1.4). The change says so in `CHANGELOG.md` and has a vector. A rule that would refuse a file a conforming writer could have written is a major change.

**Major** (2.0): anything else: a change of meaning, removal or rename of a member, a new required member or entry, a new compression method, a new hash or signature algorithm that older readers cannot skip, ZIP64.

## 6.3 Readers and newer versions

* **File format.** A reader of version 1 MUST read every `format_version` 1.x.y and MUST refuse another major (`013`).
* **Records.** `schema` numbers the shape of a record; an addition does not raise it. A `schema` greater than 1 is refused for `project.json` (`013`) and reported for a branch (`024`), so it is raised only with a new major.
* **Branch formats.** A program MUST accept every minor of the major of a branch format it handles, and MUST refuse another major (`024`), leaving the branch untouched. When it rewrites a branch of a newer minor it keeps that number.
* **Unknown members.** Readers MUST ignore members they do not know in every JSON record, board and schematic models included, and writers MUST write them back.
* **Unknown keys in text files.** Readers MUST ignore a key they do not know in a text file read from a project (`branches/common-rules.md`), so a new key is a minor change of the branch format. Programs released before this rule may refuse such a file.
* **Unknown words and languages.** Readers MUST accept an artifact name, a document kind, an attachment kind or a language they do not know (chapters 3 and 7).
* **Unknown branches and files.** Always kept byte for byte.

## 6.4 How to propose a change

1. Open an issue in the specification repository with: the problem, the proposed text, the affected chapters and schemas, the class of change (patch, minor, major), what an implementation of the current version does with a new file, and at least one test vector.
2. A change is accepted when the text, the schema, the vectors and `tools/validate.py` agree, and the reference implementation (EH3D-COMMON, or the program that owns the branch) has been checked against them.
3. The registry (chapter 7) is updated in the same change.
4. A published version of this specification is never edited in meaning; a correction is a patch release with a `CHANGELOG.md` entry.

## 6.5 Third parties

Data of your own goes in a branch `x-<name>`; it is kept by every writer and never interpreted. It needs no registration. A name without `x-` is reserved for this registry, and since 1.2 so is the name of a member of a record (2.2).

## 6.6 From 1.0 to 1.1

| A 1.0 implementation with a 1.1 file | Result |
| --- | --- |
| Branches `code`, `firmware`, `assembly`, `test`, `production`, `product` | Kept byte for byte, verified by integrity, counted in the content hash and the project signature; not interpreted |
| `common/release.json` | A file of `common` like any other |
| `project_id`, `record_hash` | Unknown members: kept and signed; not checked |
| `format_version` 1.1.0 | Read (6.3) |
| An entry above 256 MiB in a new branch | The **whole file** is refused (`011`): a 1.1 writer never makes one |

A 1.0 file is a valid 1.1 file, except one that breaks a rule of chapter 1.4. No conforming writer makes such a file. Nothing has to be migrated.

## 6.7 From 1.1 to 1.2

| A 1.1 implementation with a 1.2 file | Result |
| --- | --- |
| `extensions` in `project.json` | Unknown member: kept and signed; not checked |
| `preview` in `common/meta/meta.json` | Unknown member: kept; the picture is a file of `common` like any other |
| `extension.json` in an extension | A file of the extension |
| `format_version` 1.2.0 | Read (6.3) |

A 1.1 file is a valid 1.2 file and nothing has to be migrated. What keeps the rules of 1.1 passes in 1.2: the new findings `027` to `033` are warnings.

A file that already broke a written rule of 1.1, and that a reader let pass, may now get the code of that rule. No conforming writer makes one. `tools/validate.py` of 1.1 did not see: a ZIP64 extra field only in a local header (`005`, 1.2), an address of an attachment above 2048 bytes, or one of a file inside that has a user, white space or a control character (`015`, 3.4), and a line feed at the end of a text whose pattern does not allow it (`015`, 1.4). It refused one address that is right, with an `@` after the host part.

A 1.1 writer that changes an extension and signs the project again leaves an old `extensions` list behind: a 1.2 reader reports `029` (4.7).
