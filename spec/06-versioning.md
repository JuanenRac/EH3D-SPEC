# 6. Versions and evolution

## 6.1 Four independent numbers

| Number | Where | This version |
| --- | --- | --- |
| Specification | this repository (`CHANGELOG.md`) | 1.0 |
| Format of the file | `format_version` | `1.0.0` |
| Container rules | `container_version` | `1.0` |
| Format of a branch | `branch.json` `format` | per branch, chapter 7 |

The record schema (`schema`) numbers each JSON record. The program version (`app_version`) says nothing about formats.

## 6.2 What a version may change

**Patch** (specification 1.0.x): wording, corrections, more test vectors. No change of any file or of any conforming behaviour.

**Minor** (1.x): only additions that an implementation of the previous version can live with:

* new optional members in records whose readers ignore and keep unknown members;
* new branch names, artifact names, attachment kinds, document kinds that readers may treat as unknown;
* new diagnostic codes;
* new optional files in a branch;
* a new minor of a branch format.

**Major** (2.0): anything else: a change of meaning, removal or rename of a member, a new required member or entry, a new compression method, a new hash or signature algorithm that older readers cannot skip, ZIP64.

## 6.3 Readers and newer versions

* **File format.** A 1.0 reader MUST refuse a `format_version` of another major **and** of a greater minor (`013`). The container is strict on purpose: a newer minor of the file format is therefore not forward compatible, and a new minor of the file SHOULD be issued only when older readers must not open the file. Additions that older readers may open MUST NOT raise `format_version`.
* **Records.** A `schema` greater than 1 is refused for `project.json` (`013`) and reported for a branch (`024`).
* **Branch formats.** A program declares the branch formats it handles. In version 1.0 the programs of the suite handle exactly `1.0` of their own branch and refuse another (`024`), leaving it untouched. A program that only reads an artifact of another branch SHOULD accept a greater minor of the same major.
* **Unknown members.** Readers MUST ignore members they do not know in `project.json`, `branch.json`, the branch index, dependencies and the optional records, and writers MUST write them back. **Exception:** the board and schematic models of the `pcb` branch refuse unknown members (chapter `branches/pcb.md`); adding a member there needs a new major of that branch format.
* **Unknown branches and files.** Always kept byte for byte.

## 6.4 How to propose a change

1. Open an issue in the specification repository with: the problem, the proposed text, the affected chapters and schemas, the class of change (patch, minor, major), what an implementation of the current version does with a new file, and at least one test vector.
2. A change is accepted when the text, the schema, the vectors and `tools/validate.py` agree, and the reference implementation (EH3D-COMMON, or the program that owns the branch) has been checked against them.
3. The registry (chapter 7) is updated in the same change.
4. A published version of this specification is never edited in meaning; a correction is a patch release with a `CHANGELOG.md` entry.

## 6.5 Third parties

Data of your own goes in a branch `x-<name>`; it is kept by every writer and never interpreted. It needs no registration. A name without `x-` is reserved for this registry.
