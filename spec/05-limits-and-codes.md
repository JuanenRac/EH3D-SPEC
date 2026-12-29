# 5. Limits and diagnostic codes

## 5.1 Limits of a `.eh3d` file (version 1.2)

| Limit | Value | Code |
| --- | --- | --- |
| Entries | 50000 | `011` |
| Bytes of a name | 240 | `001` |
| Total uncompressed bytes | 4 GiB minus 1 | `011` |
| One entry | 256 MiB | `011` |
| One entry under `cad/`, `3dp/`, `cnc/`, `pnp/`, `laser/`, `manufacturing/` | 1 GiB | `011` |
| A record read into memory: `project.json`, `<branch>/branch.json` and the optional records of chapter 3 (`common/meta/meta.json`, `docs/<name>/index.json`, `attachments/index.json`, `<branch>/origin/report.json`), and since 1.1 `common/release.json`, `code/code.json`, `firmware/firmware.json`, `assembly/assembly.json`, `test/test.json`, `product/product.json`, `production/lots/<lot>/lot.json` | 16 MiB | `011` |
| `integrity.json` | 64 MiB | `011` |
| Audit log (`audit/log.jsonl`) | 64 MiB | `011` |
| Central directory of the archive | 64 MiB | `011` |
| Time and memory of a strict reading in the suite | 120 s, 256 MiB | `012` |

The branches `code`, `firmware`, `assembly`, `test`, `production` and `product` have the general limit of 256 MiB per entry, because a reader of version 1.0 applies it to them.

The picture `preview` of `common/meta/meta.json` has at most 2 MiB; more is the warning `030` and not a refusal (chapter 3.1).

`units.jsonl`, `issues.jsonl` and `signature.json` of a lot, `extension.json` and `inventory.cdx.json` have the general limit. A reader that reads them into memory SHOULD set a lower limit of its own, not below 16 MiB, and say what it did not read.

A size is that of the entry uncompressed, as it is stored (an encrypted file with its 41 bytes). Every limit applies when the file is opened, also to entries the reader does not read.

A reader MUST enforce the size limits on the announced sizes before decompressing and again while decompressing; an entry that gives another size than announced is `007`. The time and memory budget is a property of a reader and not of a file.

## 5.2 Codes

A code never changes its meaning. A code is never reused. All are errors except `019` and `027` to `033`, which are warnings: they never make a file fail.

| Code | Title | When |
| --- | --- | --- |
| `EH3D-PKG-001` | Invalid entry name | Name rules (1.2) |
| `EH3D-PKG-002` | Duplicate entry name | Also differing only in case or normalisation |
| `EH3D-PKG-003` | Link, device or special entry | |
| `EH3D-PKG-004` | Explicit directory entry | |
| `EH3D-PKG-005` | ZIP64 records not allowed | Also a ZIP64 extra field in a local header |
| `EH3D-PKG-006` | Encrypted entry or compression method not allowed | |
| `EH3D-PKG-007` | Damaged archive | Also data after the end, several disks, CRC or size mismatch, a local header or data descriptor that differs, entries that overlap |
| `EH3D-PKG-008` | General-purpose flags not allowed | |
| `EH3D-PKG-009` | Entry outside the allowed roots or required entry missing | |
| `EH3D-PKG-010` | Integrity record missing, incomplete or different | |
| `EH3D-PKG-011` | Limit exceeded | |
| `EH3D-PKG-012` | Time or memory budget exceeded | |
| `EH3D-PKG-013` | Format version newer than supported | |
| `EH3D-PKG-014` | Atomic replacement failed | Writing only |
| `EH3D-PKG-015` | Branch or project record missing or invalid | |
| `EH3D-PKG-016` | Branch content hash differs from its record | |
| `EH3D-PKG-017` | Write to a branch of another application refused | Writing only |
| `EH3D-PKG-018` | Reference between branches invalid or dangling | |
| `EH3D-PKG-019` | Derived data out of date | Warning (2.7) |
| `EH3D-PKG-020` | Branch or project sealed read-only | Writing only |
| `EH3D-PKG-021` | Signature does not verify | |
| `EH3D-PKG-022` | Signature required but missing or its key unknown | |
| `EH3D-PKG-023` | Branch encrypted and its key not available | |
| `EH3D-PKG-024` | Branch format version newer than supported | |
| `EH3D-PKG-025` | File changed on disk since it was read | Writing only |
| `EH3D-PKG-026` | Signature there already and its replacement not agreed | Writing only |
| `EH3D-PKG-027` | Name that some systems cannot hold or that misleads | Warning, since 1.2 (1.5, 3.4) |
| `EH3D-PKG-028` | Records of manufacture that do not agree | Warning, since 1.2 (10.8) |
| `EH3D-PKG-029` | Extensions are not those the project signature names | Warning, since 1.2 (4.7) |
| `EH3D-PKG-030` | Preview that cannot be used | Warning, since 1.2 (3.1) |
| `EH3D-PKG-031` | Encryption that this version cannot open | Warning, since 1.2 (4.2); to decrypt it is refused with `015` |
| `EH3D-PKG-032` | Attachment whose identifier is not that of its content or address | Warning, since 1.2 (3.4); to hand it over it is refused with `015` |
| `EH3D-PKG-033` | Bytes after the end of the compressed data of an entry | Warning, since 1.2 (1.2) |

## 5.3 Refusals and findings

Codes 001 to 013 refuse the whole file, as do 015 when `project.json` cannot be read and 009 or 010 as stated above. The others are findings about one branch or about the project: the file opens and the rest stays usable.

When a file has several defects, a reader reports at least one of them; which one is not fixed, except that the checks run in this order: ZIP structure and entries (chapter 1), required records, `project.json` and its versions, entry roots, integrity, then the findings.
