# 8. Open points and programs not yet conforming (informative)

## 8.1 Open in version 1.0

1. **Canonical JSON.** Only `project.json`, `branch.json`, `integrity.json` and the audit log are written canonically by every writer. Program records and most reports inside branches are indented.
2. **Registry of names.** The reference library lists the branch names it knows without `isocam` and `camdebug`. The list is not used to refuse anything.
3. **Plans as text.** The text plans of DRILLPRO and ROUTEPRO are reports in the language of the program and are not meant to be parsed.
4. **`vision`** is reserved.
5. **No conformance vectors for encryption** (the ciphertext is random) and none for the limits that need very large files.

## 8.2 What released programs of the suite do not follow yet

These rules are part of version 1.0. The versions below were released before all of them were written; a later version of a program may already follow them.

| Released versions | What differs |
| --- | --- |
| EH3D-COMMON up to 0.5.2 and the programs built on it | A document kind or a language they do not know is the finding `015` (3); local names are not compared (1.2); unknown members inside `seal`, `signature`, `encryption` and the records of chapter 3 are lost when a record is written again (2.8); an empty `id` or `name` is not refused (2.2); an attachment index without `schema` is `015` (3.4); the limits of the audit log and of the optional records are not applied when a file is opened (5.1) |
| SUITE-LAUNCHER up to 0.1.4 | Writes the older shape of the `manufacturing` job (`branches/manufacturing.md`); refuses a newer minor (6.3) |
| PHOENIX-PCB up to 0.3.3 | A project made from the command line gets an identifier derived from its content, not a UUID version 7 (2.6) |
| PHOENIX-CAD up to 0.2.5 | Accepts only format 1.0 of `cad` and `docs/cad` (6.3); a project made from the command line does not get a UUID version 7 (2.6) |
| PHOENIX-PNP up to 0.2.7, PHOENIX-LASER up to 0.2.7, PHOENIX-3DP up to 0.2.0 | Refuse an unknown key in a text file read from a project (`branches/common-rules.md`) |
| EH3D-STUDIO up to 0.3.5 | Does not verify integrity and accepts stored entries (1.2, 2.4) |
