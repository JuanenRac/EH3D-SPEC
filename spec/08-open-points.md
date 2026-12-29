# 8. Open points and programs not yet conforming (informative)

## 8.1 Open in version 1.0

Points 6 to 11 were answered by version 1.1 (chapters 1.4, 4.2 and 4.6); they are kept for the readers of files made before.

1. **Canonical JSON.** Only `project.json`, `branch.json`, `integrity.json` and the audit log are written canonically by every writer. Program records and most reports inside branches are indented.
2. **Registry of names.** The reference library lists the branch names it knows without `isocam` and `camdebug`. The list is not used to refuse anything.
3. **Plans as text.** The text plans of DRILLPRO and ROUTEPRO are reports in the language of the program and are not meant to be parsed.
4. **`vision`** is reserved.
5. **No conformance vectors** for the limits that need very large files (chapter 9). The writing rules have theirs since 1.2 (chapter 11.3).
6. **A member name twice in one object.** Canonical JSON cannot hold it, but this version does not say what a reader does with it. Readers differ: one reports the record as invalid (`015`), another takes the last value.
7. **Half a surrogate pair** (for example `\ud800`) and a number no double holds (`1e999`) are accepted by some JSON libraries and refused by others.
8. **The password of an encrypted branch** is not normalised by any rule: the same text typed with another Unicode form gives another key.
9. **How deeply a record may be nested** is not stated; a JSON library may stop at 128 levels.
10. **What the signatures do not cover** (chapter 4.5): a project signature leaves the `branch.json` records out, and a branch signature does not name the project.
11. **Entries whose records overlap** in the archive (one local record inside the data of another) are not forbidden by name; each entry is still checked against `integrity.json` and the size limits.

## 8.2 What released programs of the suite do not follow yet

These rules are part of version 1.0. The versions below were released before all of them were written; a later version of a program may already follow them.

| Released versions | What differs |
| --- | --- |
| EH3D-COMMON up to 0.5.2 and the programs built on it | A document kind or a language they do not know is the finding `015` (3); local names are not compared (1.2); unknown members inside `seal`, `signature`, `encryption` and the records of chapter 3 are lost when a record is written again (2.8); an empty `id` or `name` is not refused (2.2); an attachment index without `schema` is `015` (3.4); the limits of the audit log and of the optional records are not applied when a file is opened (5.1); a ZIP comment that holds a second central directory changes which entries are read after the checks, and bytes between the central directory and the end record are accepted (1.2); an empty document kind is accepted (3) |
| EH3D-COMMON up to 0.5.5 | Keeps `extensions` when it leaves an extension out and signs (4.7); reports `015` for the name of an attachment that is not safe (3.4); opens a `project.json` without `branches` instead of reporting `015` (2.2) |
| EH3D-COMMON up to 0.5.6 | Gives a link the SHA-256 of the document and compares a file with it (3.4); does not report `031`, `032` and `033`; accepts a ZIP64 extra field in a local header (1.2), a public key that is not canonical, and an integer above 64 bits in a signed record (4.1); reports `015` for the address of an attachment without a host (3.4) |
| SUITE-LAUNCHER up to 0.1.4 | Writes the older shape of the `manufacturing` job (`branches/manufacturing.md`); refuses a newer minor (6.3) |
| PHOENIX-PCB up to 0.3.3 | A project made from the command line gets an identifier derived from its content, not a UUID version 7 (2.6) |
| PHOENIX-CAD up to 0.2.6 | Accepts only format 1.0 of `cad` and `docs/cad` (6.3); a project made from the command line does not get a UUID version 7 (2.6) |
| PHOENIX-PNP up to 0.2.7, PHOENIX-LASER up to 0.2.7, PHOENIX-3DP up to 0.2.0 | Refuse an unknown key in a text file read from a project (`branches/common-rules.md`) |
| EH3D-STUDIO up to 0.3.5 | Does not verify integrity and accepts stored entries (1.2, 2.4); accepts record members of a wrong type (2, 3) |

## 8.3 Version 1.1

1. **Paths inside an ELF image** that are kept as program text (for example in assertion messages) are not found by looking at the sections; the exporter has to build or clean the image without them (10.4).
2. **Very large data** (disk images, videos above 256 MiB) has no place in a project before a version 2.0 with ZIP64.
3. **A lot signature** names the project and the lot, not the package the factory received.
4. **Encryption for the public key of a recipient** is not defined.

## 8.4 Version 1.2

1. **The newest version of a project.** Nothing in a file says that a later one exists (4.5). A counter would be kept unchanged by writers of 1.0 and 1.1, so it could not be trusted.
2. **When something was signed.** The `signature` member is outside its own message, so a time inside it would prove nothing; a time in the record is what the signer says.
3. **The audit log** is not signed and not covered (2.9).
4. **Reference designators** named by `firmware`, `code` and `attachments` are not compared with those of `pcb`.
5. **A media type** for the file (`application/...`) is not registered.
6. Points 2 to 4 of 8.3 are still open.
