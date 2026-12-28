# Shared branches: `common`, `docs/<name>`, `attachments`, extensions and audit

| Branch | Who writes | Content |
| --- | --- | --- |
| `common` | any program | `meta/meta.json` (chapter 3.1), since 1.1 `release.json` (chapter 10.2), and other files of the project as a whole |
| `docs/project` | any program | documents of the project, with `index.json` (chapter 3.2) |
| `docs/<program>` | that program | its documents, with `index.json` |
| `attachments` | any program, only through the rules of chapter 3.4 | files attached to the project |
| `x-<name>` | anybody | anything; no `branch.json` is required, it is not listed in `branches`, not judged; it MAY say what it is in `extension.json` (chapter 3.6) |
| `audit/` | writers that are asked to | `log.jsonl` (chapter 2.9); not a branch |

Extension folders and `audit/` are listed in `integrity.json` like every entry. Extension folders are covered by the project content hash; the project signature covers them only through `extensions` (chapter 4.7).
