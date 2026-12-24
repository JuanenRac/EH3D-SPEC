# 8. Open points and programs not yet conforming (informative)

## 8.1 Open in version 1.0

1. **Unknown keys in text files.** Several text formats refuse an unknown key, unlike the JSON records (`formats/`).
2. **Canonical JSON.** Only `project.json`, `branch.json`, `integrity.json` and the audit log are written canonically by every writer. Program records and most reports inside branches are indented.
3. **Registry of names.** The reference library lists the branch names it knows without `isocam` and `camdebug`. The list is not used to refuse anything.
4. **Plans as text.** The text plans of DRILLPRO and ROUTEPRO are reports in the language of the program and are not meant to be parsed.
5. **`vision`** is reserved.
6. **No conformance vectors for encryption** (the ciphertext is random) and none for the limits that need very large files.

## 8.2 What the programs of the suite still have to change

These rules are part of version 1.0. Programs released before they were written may not follow them.

| Program | Rule |
| --- | --- |
| EH3D-COMMON and every program built on it | Read any 1.x (6.3); UUID version 7 for new projects (2.6) |
| PHOENIX-PCB | Ignore and keep unknown members of `board.json` and `schematic.json`; UUID version 7 |
| PHOENIX-CAD | Accept every 1.x of `cad` and `pcb`; UUID version 7 |
| SUITE-LAUNCHER | Write the `manufacturing` job as `branches/manufacturing.md` says |
| EH3D-STUDIO | Verify integrity; accept deflated entries only |
