# EH3D-SPEC

The specification of the `.eh3d` project file, version 1.2: one file that holds a whole project, with one branch for each program.

The normative text is in English, in [`spec/`](spec/). The other README files are translations of this page only.

Languages: **English** | [Español](README_spa.md) | [Deutsch](README_deu.md) | [Français](README_fra.md) | [Italiano](README_ita.md) | [日本語](README_jpn.md) | [Português](README_por.md) | [中文](README_zho.md)

## Contents

| Path | What it is |
| --- | --- |
| [`spec/01-container.md`](spec/01-container.md) | ZIP rules, names, canonical JSON |
| [`spec/02-project.md`](spec/02-project.md) | Records, integrity, hashes, identities, branches, references |
| [`spec/03-shared-records.md`](spec/03-shared-records.md) | Metadata, documents, import reports, attachments |
| [`spec/04-security.md`](spec/04-security.md) | Signatures, encryption, seals |
| [`spec/05-limits-and-codes.md`](spec/05-limits-and-codes.md) | Limits and diagnostic codes |
| [`spec/06-versioning.md`](spec/06-versioning.md) | Versions and how to propose a change |
| [`spec/07-registry.md`](spec/07-registry.md) | Branch names, artifacts, identifiers |
| [`spec/08-open-points.md`](spec/08-open-points.md) | What the current version leaves open |
| [`spec/09-traceability.md`](spec/09-traceability.md) | Which vectors show each rule |
| [`spec/10-factory-package.md`](spec/10-factory-package.md) | Package for manufacture and its return |
| [`spec/11-conformance.md`](spec/11-conformance.md) | How to show that a reader or a writer agrees |
| [`spec/branches/`](spec/branches/) | One chapter per branch format |
| [`spec/formats/`](spec/formats/) | The keys of every text file inside the branches |
| [`schemas/`](schemas/) | JSON Schemas |
| [`registry/`](registry/) | Names and codes for programs (`registry.json`) |
| [`vectors/`](vectors/) | Valid and invalid files with the expected result (`vectors.json`); cases of writing (`writing.json`) |
| [`tools/`](tools/) | Vector maker, validator and a small writer (Python 3, standard library only) |

## Use

```
py -3 tools/validate.py project.eh3d
py -3 tools/make_vectors.py
py -3 tests/test_validate.py
py -3 tools/make_registry.py
py -3 tools/compare_reader.py path/to/eh3d-project
py -3 tools/compare_writer.py path/to/a-writer
```

The last two run every vector, or every case of writing, through an implementation and print the differences.

The validator ends with `VERIFY=PASS` (exit 0) or `VERIFY=FAIL` (exit 2); `--json` gives the answer to a program. It does not decrypt branches and does not judge the content of program files.

`vectors/encryption.json` holds the known answers of the encryption of a branch (chapter 4.2) and `vectors/signatures.json` the signatures that a verifier must accept or refuse (chapter 4.1).

## Conformance

A reader passes when, for every entry of `vectors/vectors.json` whose `parts` it supports, it refuses the file with the code in `open`, or opens it (`"ok"`) and reports the findings listed. `options` states the public key and the signatures that are required. Where a file has one defect the code is fixed; a reader MAY report more findings only if the specification asks for them. A writer passes when it gives the expected project, or refuses with the expected code, in every case of `vectors/writing.json`. Chapter 11 has the details.

## Project status

| Area | Status |
| --- | --- |
| Specification 1.2 | 🟡 |
| Schemas | 🟡 |
| Conformance vectors | 🟢 |
| Cases of writing | 🟢 |
| Validator | 🟢 |
| Encryption vectors | 🟢 |

## License

The text of the specification (`spec/`, the README files and `schemas/`) is licensed [CC BY 4.0](LICENSE-DOCS). The scripts in `tools/` and `tests/` are [GPL-3.0-or-later](LICENSE). The test vectors in `vectors/` are dedicated to the public domain under [CC0-1.0](vectors/LICENSE): any program, whatever its licence, may use them.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
