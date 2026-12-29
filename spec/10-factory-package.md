# 10. The package for manufacture and its return

Added in version 1.1. This chapter is about what **programs** do when a project is handed to a factory and when the factory hands something back. Only `common/release.json` is a matter of the format; a file that does not follow the rest of the chapter is still a valid `.eh3d`.

## 10.1 Exporting

"Export for manufacture" makes a **new** file from a project according to a profile. The original is not changed.

1. The exporter MUST verify the source (chapters 2 and 4) before reading it.
2. It copies the entries of the chosen branches byte for byte, except what 10.4 cleans, the `origin/` folders that are left out (10.5) and the `preview` that rule 5 leaves out. It keeps `id` and `name` of the project. A branch whose files change gets its new `content_hash` and loses its signature unless the owner signs again; a reference to it from another branch becomes out of date (`019`); the exporter MUST tell the person.
3. It removes the references to branches that are not in the new file (chapter 2.8, rule 7). That rewrites a `branch.json`, which drops its signature unless the owner signs again; the exporter MUST tell the person.
4. It writes `common/release.json` (10.2).
5. It leaves out the `preview` of `common/meta/meta.json`, picture and member, when a branch of the original is left out, unless the person says yes after seeing it: a picture can show what was left out (since 1.2).
6. It MUST show the list of files that leave, `attachments` and `docs` included, before writing.
7. It MUST NOT include `audit/` or `x-` folders unless the person marks them.
8. It MUST sign the project (10.3).
9. It writes a new index of branches and a new `integrity.json`.

A seal is kept, and the new file is signed with it (4.3). A **branch** that is sealed and would have to change to leave (rules 2, 3 and 5, and `common`, which always gets `release.json`) stops the export with `020`: the person unseals a copy first. An encrypted branch that would have to change, or whose content rule 10.4 has to check (`firmware`, `common`, `production`), stops it with `023`. A program MUST NOT export over an existing file.

## 10.2 common/release.json

Schema: `schemas/release.schema.json`. Optional; a record like those of chapter 3 (`015` when invalid, at most 16 MiB). `common` then has a `branch.json` like every branch.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `id` | UUID version 7 of this package |
| `created` | optional time |
| `profile` | `pcb-fab`, `assembly`, `ems`, `developer`, `return`; open word |
| `project_id` | MUST equal the `id` of `project.json` (`015`) |
| `marked` | optional list of the sources the person marked by hand for this export: `code`, `cad`, `origin` (10.5) |
| `revision` | optional text |
| `source.content_hash` | project content hash of the original (chapter 2.5) |
| `source.branches` | list of `{id, format, content_hash, included}`: **every** branch of the original, also the ones left out |

`included` true requires the branch to be in the file (`015`). The hash of a branch that is not in the file says which revision was used and gives nothing of its content; its **name** is visible.

## 10.3 Signing

A program MUST NOT export for manufacture without a project signature. It is made on the computer of the owner; the secret key is not sent to a server and not put in the file. A receiver that was given the public key through another way SHOULD require the signature (`022`).

Since version 1.1 the signature of the project covers the `branch.json` records and a branch signature names the project (chapter 4.6).

This is a rule of programs, not of the format: an unsigned file with `common/release.json` opens.

## 10.4 Inventory of licences

`code/inventory.cdx.json` and `firmware/inventory.cdx.json` are CycloneDX documents in JSON (`bomFormat` `CycloneDX`), with one component per third party part: name, version, licence, origin. Schema of the members this specification relies on: `schemas/inventory.schema.json`; everything else of CycloneDX is allowed.

* A program MUST NOT export firmware images for manufacture without `firmware/inventory.cdx.json`.
* When a component is under a copyleft licence, or its licence is unknown, the exporter MUST warn and name the component. It does not decide: the licence may require the sources to be offered, and only the person can judge that.

The licence of the project itself stays in `common/meta/meta.json`.

### ELF images

An `elf` image holds paths of the computer that built it and names of the program. **An exporter MUST remove both from every ELF image before it leaves**, in every profile: the symbol table, the debug sections and any other source path. When it cannot, it MUST NOT export that image. The original project is not changed. The exporter then writes the new `size` and `sha256` in `firmware.json`; `source` stays.

In a file with `common/release.json`, an image of the `firmware` branch that is of `kind` `elf`, or is an ELF file, MUST be readable and MUST have no section of type symbol table (`SHT_SYMTAB`) and no section whose name starts with `.debug`, `.zdebug`, `.stab`, `.gnu.debug` or `.gnu_debug` (`015`). The dynamic symbol table, which a loader needs, may stay. An image whose section count is kept elsewhere (extended numbering) is not accepted.

## 10.5 Profiles

The five profiles of the suite are starting points that the person MAY edit.

| Profile | Branches | Not included unless marked |
| --- | --- | --- |
| `pcb-fab` | `manufacturing`; `pcb` optional | everything else, `origin/` |
| `assembly` | `manufacturing`, `pnp`, `assembly`; `pcb` optional | `code`, `cad`, `origin/` |
| `ems` | `manufacturing`, `pcb`, `pnp`, `assembly`, `3dp`, `cnc`, `laser`, `firmware`, `test`, `product` | `code`, `cad`, `origin/` |
| `developer` | every branch | |
| `return` | `production` | everything else |

`common` is in every package. `docs/<name>` goes with the branch `<name>`; `docs/project` and `attachments` are offered and not included without a yes.

**Sources** are the branch `code`, the design of the branch `cad` and the `origin/` folder of every branch (the files a design was imported from and their report), with `docs/code` and `docs/cad`. **They MUST NOT be in a package of another profile than `developer` unless the person marks them by hand for that export.** A saved or edited profile does not replace the mark.

The exporter writes each mark in `marked` of `release.json`: `code`, `cad` or `origin`. A file whose `release.json` has another profile than `developer`, one it does not know included, and holds `code` or `docs/code`, `cad` or `docs/cad`, or an entry under an `origin/` folder, without the matching word, is invalid (`015` on `common`). `origin/` is left out whole, report included.

## 10.6 The return

The factory returns one `.eh3d` per lot, with the `id` of the project, `production/lots/<lot>/`, `common/release.json` of profile `return` and nothing of the design.

The owner **imports** it:

1. verify the file, and the signature of the lot when there is one;
2. refuse a `project_id` that is not that of the project, unless the person says so;
3. copy the folder of the lot byte for byte into `production`;
4. MUST NOT replace a lot that is already there with other bytes without the agreement of the person.

## 10.7 Encrypting for a factory

A branch is encrypted with a password (chapter 4.2); one password per branch. The password goes to the factory through another way than the file. Encryption for the public key of a recipient is not in this version.

## 10.8 Records that agree with each other (version 1.2)

Each record of manufacture can be right and the whole still wrong: a unit passed without a test, or programmed with another image. A reader that knows the branches named here compares them and reports the **warning** `028` on the branch in the last column. It says that a person has to look, not who is wrong.

| What is compared | Only when | On |
| --- | --- | --- |
| `steps[].firmware` of `test.json` names a target and an image of `firmware.json` | `firmware` is there | `test` |
| Each result of a unit names a step of the plan | the unit has the plan of the file (below) | `production` |
| A step with `min` or `max` that passed has as `value` a number within them; without a number, or with one written as text, nobody can check it | the same | `production` |
| A unit of `result` `pass` passed every required step; without `test` it passed none | the same | `production` |
| The `sha256` of each `programmed` image is that of `firmware.json` | `built_from.firmware` is the current hash of `firmware` | `production` |
| A unit of `result` `pass` has every `programmed` image `verified` | always | `production` |
| `path` of a manual in `product.json` is a file of the project | there is no `common/release.json` | `product` |

* **The plan of the file:** `plan` and `version` of `test` in the unit are those of `test.json`. A unit without `test` has it unless `built_from.test` of its lot is another hash than the current one of the branch `test`.
* **The last one counts:** of several results of one step, or several `programmed` items of one target and image, only the last is compared. A unit that was repaired keeps its line, with the new results after the old ones, and `result` is the final one (`branches/production.md`).
* A branch that is absent, encrypted or without its record is not compared.
* The comparison is made only when no record has the finding `015`.
* A program that imports a return (10.6) MUST make these comparisons with the project it imports into, and show the result before it writes.
* A lot made with an older plan or older images is not compared and is not wrong for it.
