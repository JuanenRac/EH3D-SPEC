# 8. Open points of version 1.0 (informative)

These are places where the reference implementations do not give one fixed answer. This version describes what they do; a later version may tighten them.

1. **Contents of program text formats.** The keys and columns of `slice.txt`, `printer.txt`, the laser `.cfg` files, `tools.txt`, `motion.txt`, `machine.cfg`, the PnP tables, the plans of DRILLPRO and ROUTEPRO and the domains of `project.phoenixproj` are fixed by their programs, not by this specification.
2. **The `manufacturing` job has two shapes** (`branches/manufacturing.md`).
3. **Canonical JSON.** Only `project.json`, `branch.json`, `integrity.json` and the audit log are written canonically by every writer. Program records and most reports inside branches are indented.
4. **Strict versions.** The file format refuses a newer minor, and programs refuse any branch format other than exactly `1.0`, so a minor of a branch format is not yet readable by older programs.
5. **The board and schematic models refuse unknown members**, unlike every other record.
6. **Identifiers.** Projects get version 4 shaped UUIDs or other strings, while object identifiers are version 7.
7. **Registry of names.** The reference implementation lists the branch names it knows without `isocam` and `camdebug`. The list is not used to refuse anything.
8. **`dir` of hierarchical pins and sheet ports** in `schematic.json` is not enumerated here.
9. **No conformance vectors for encryption** (the ciphertext is random) and none for the limits that need very large files.
