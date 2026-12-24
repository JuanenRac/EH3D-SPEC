# Rules shared by the branches of the programs

These apply to `pnp`, `3dp`, `laser`, `cnc`, `autolevel`, `camdebug`, `manufacturing` and the manufacturing result branches, which are written the same way.

## The program record

The branch holds `<name>.json` (for example `laser.json`): a JSON object that says which file is what. Schema: `schemas/program-record.schema.json`.

* It has `"schema": 1`.
* It is written indented (not canonical) and ends with a line feed. A reader accepts any valid JSON.
* A value that names a file is a name relative to the branch folder. A list is an array of names.
* Members a program does not know are kept.
* It MAY be absent in a branch written by another tool; the program then finds nothing chosen.

## Common folders

| Folder | Content |
| --- | --- |
| `origin/` | The original of an import, byte for byte, with `origin/report.json` (chapter 3.3). A file named `report.json` is kept as `origin/original-report.json`. |
| `taken/<source>/<name>` | A copy of a file of the branch `<source>`, with a reference in `depends` (artifact version 1, `uses` naming the copy). |

A program MUST NOT take from its own branch. A copy is never updated on its own.

## Format check

A program handles major 1 of its branch. Every 1.x is read and what is not known is kept; another major is refused (`024`) and the branch is left untouched. A branch whose `branch.json` cannot be read is not written (`015`).

## Secrets

A project is passed on. A program MUST NOT put into it a token or a credential of a server or machine link.
