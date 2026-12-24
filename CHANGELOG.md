# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added

- Version 1.0 of the `.eh3d` specification: container, project records, integrity, content hashes, references, shared records, signatures and encryption, limits and diagnostic codes, versioning policy and registry.
- One chapter for every branch format, and the list of open points.
- JSON Schemas of the JSON records.
- Conformance vectors with the expected result of each, the script that makes them, a validator written with the Python standard library and its tests.
- The keys and grammar of every text file inside the branches (`spec/formats/`).
- A workflow that runs the tests and compares the vectors with the reference reader.

### Changed

- A key that a reader does not know in a text file read from a project is ignored, told and kept, no longer a reason to refuse the file. Files of the person on disk are not covered.
- A wrong use of `validate.py` and `compare_reader.py` ends with exit code 2 (it was 64), as the convention of the command-line tools of the suite says.
- A reader reads every 1.x of the file format and of each branch format, and keeps what it does not know, board and schematic models included.
- New projects are identified by a UUID version 7.
- The `manufacturing` job is the `project.json` of `.eh3dproj`.
- Every reader verifies integrity.
