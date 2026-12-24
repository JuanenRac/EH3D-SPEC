# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [1.0.0] - The .eh3d format, version 1.0

### Added

- Version 1.0 of the `.eh3d` specification: container, project records, integrity, content hashes, references, shared records, signatures and encryption, limits and diagnostic codes, versioning policy and registry.
- One chapter for every branch format, and the list of open points.
- JSON Schemas of the JSON records.
- Conformance vectors with the expected result of each, the script that makes them, a validator written with the Python standard library and its tests.
- The keys and grammar of every text file inside the branches (`spec/formats/`).
- A workflow that runs the tests and compares the vectors with the reference reader.

### Changed

- A reader ignores a document kind and a language of a text it does not know, so a minor version can add them; the text, the schemas, the validator and the vectors say so.
- The name of the local header of an entry must be that of the central directory. The limits of `integrity.json`, the central directory, the audit log and every record are listed, and the validator applies them.
- Written down or made precise: the core writer level, the limits of `id` and `name`, unknown members at any depth, a signature of an unknown algorithm, translations between documents without a language, `schema`, `danger` and `added` of the attachment index.
- `manufacturing` has no program record. Program behaviour in `formats/pnp.md` and `formats/cad.md` is corrected or marked as informative, and the table of released programs that differ is brought up to date.
- The test vectors are licensed CC0-1.0, so that any program can use them.
- A key that a reader does not know in a text file read from a project is ignored, told and kept, no longer a reason to refuse the file. Files of the person on disk are not covered.
- A wrong use of `validate.py` and `compare_reader.py` ends with exit code 2 (it was 64), as the convention of the command-line tools of the suite says.
- A reader reads every 1.x of the file format and of each branch format, and keeps what it does not know, board and schematic models included.
- New projects are identified by a UUID version 7.
- The `manufacturing` job is the `project.json` of `.eh3dproj`.
- Every reader verifies integrity.
