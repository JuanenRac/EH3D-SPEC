# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added

- Vector `future-minor`: a project whose `format_version` is a minor later than the current one is read. The older vector `newer-minor` uses 1.1.0, which is no longer newer than the format; no existing vector changes.
- Vector `name-with-a-final-sigma`: two names that stay two, because the full lower-casing of chapter 1.2 ends the first in a final sigma; a reader that lower-cases letter by letter takes them for one. No existing vector changes.
- Dependabot for the actions of the workflow, and templates for pull requests and issues.

## [1.2.0] - Version 1.2 of the format

Version 1.2 of the format: names that every system can hold, extensions under the signature, records that agree with each other and cases for writers. A 1.1 file is a valid 1.2 file and nothing has to be migrated.

### Added

- Warning `027` for a name that some systems cannot create or that misleads the person who reads it, and rules to take such a file out (chapter 1.5).
- Optional member `extensions` of `project.json`: the project signature covers the `x-` folders, and one changed or added after signing gives the warning `029` (chapter 4.7).
- Warning `028` when the test plan, the images, the lots and the manuals do not agree with each other, for example a unit passed without a required test. The last result of each step counts, so a unit that was repaired keeps one line (chapter 10.8).
- Optional `preview` picture in `common/meta/meta.json`, with the warning `030` when it cannot be used, left out of a package for a factory unless the person says yes (chapters 3.1 and 10.1).
- Optional `extension.json`, with which an `x-` folder says what it is (chapter 3.6).
- Chapter 11, conformance: what a program may claim, by parts that each vector names, and cases for writers (`vectors/writing.json`, `tools/compare_writer.py`) with a small writer that passes them (`tools/write.py`).
- `registry/registry.json`, the names and codes for programs, made from the chapters; `--json` in the validator.
- Warning `031` when a branch says it is encrypted in a way that this version cannot open: another algorithm or key derivation, parameters that are absent or outside the limits, or a file too short to be an encrypted one. The file opens and the branch is kept; decrypting it is refused with `015`, with cases in `vectors/encryption.json` (chapter 4.2).
- Warning `032` when the identifier of an attachment is not that of its content in several parts. A program compares the whole content before it hands an attachment over (chapter 3.4).
- Warning `033` for bytes after the end of the compressed data of an entry (chapter 1.2).
- `vectors/signatures.json`, signatures that a verifier must accept or refuse, and four vectors of them.
- The part `encryption` in the validator and in the vectors.

### Changed

- The name of an attachment has a written rule for writers; one that breaks it is the warning `027` (chapter 3.4).
- Shared branches and the branches of one program are told apart when a branch is created, and it is said when a reference of a sealed or an encrypted branch can be removed (chapter 2.8).
- A seal and a signature are put in one write, and an exported package keeps the seal and is signed (chapters 4.3 and 10.1).
- `outline2d` version 2, with cutouts and keep-outs, and version 8 of the `mechanical` domain of `cad`.
- `settings/air.json` of the `laser` branch and the `figures` member of `cnc.json`.
- New keys of `machine.cfg`, `laser.cfg` and `motion.txt`, the `skip` column of the feeders, and two more credentials that never travel. A reader ignores an unknown section of a text file of a project.
- A forbidden zone of `laser.cfg` reaches 100000 mm, as in the program.
- Names of members without `x-` are reserved for the specification.
- Written down: `null` in the place of a list or of a text is `015`, `branches` is always there, a `schema` member has no point, the numbers of a version have 1 to 9 digits (also in the schemas), and how numbers are written in the files of `pnp`.
- The verification of Ed25519 is written in full: S below the order of the group, canonical points, no point of small order, and the equation without the cofactor (chapter 4.1).
- The identifier of a link is the SHA-256 of the document it points to, and a program compares the document with it. The official example gave that of the address and is corrected (chapter 3.4).
- One definition of an address and of its host part, measured in bytes, for every record (chapter 3).
- Written down: a JSON record with a byte order mark is invalid, `$` in a pattern is only the end of the text, and an integer that no double holds is judged from its text when a signature is checked (chapters 1.4 and 4.1).
- Written down: `klipper.response_wait_ms` is compared with 1000 times `klipper.busy_limit_s`, with examples.
- `branch.schema.json` has the members and the limits of the encryption of this version.
- The seven translated READMEs have the chapter about conformance, all the commands and the same status table as the English one.
- The workflow compares the vectors with a fixed commit of the reference reader, in `tools/reader_ref.txt`.
- Written down: how names are lower-cased, that the unknown members of the index stay when a branch is written, and that a writer leaves `format_version` as it is.

### Fixed

- `validate.py` did not see a ZIP64 extra field that is only in a local header.
- `validate.py` measured the address of an attachment in characters and not in bytes, looked for a user after the host part, and did not look at the address of a file inside.
- `validate.py` accepted a line feed at the end of a text whose pattern does not allow it.

## [1.1.0] - Branches of manufacture, the package for a factory and stricter reading

### Added

- Branches `code`, `firmware`, `assembly`, `test`, `production` and `product`, format 1.0, with their schemas and vectors.
- `common/release.json`, the package for manufacture, its profiles and the return of a lot (chapter 10), with the inventory of licences in CycloneDX.
- Signature of a production lot (`eh3d-lot-signature-v1`).
- Optional members `project_id` of `branch.json` and `record_hash` of the index of branches.
- The validator checks the records of the new branches.
- Optional member `marked` of `common/release.json`.
- The validator applies the stricter reading, what signatures cover and the rules of a package that a file can show, with valid and invalid vectors of each, password cases in `vectors/encryption.json` and tests with fixed seeds.

### Changed

- The `cad` design and the `origin/` folders are sources: they leave only marked by hand, and the `ems` profile no longer holds `cad`.
- ELF images lose symbols, debug sections and source paths when they are exported.
- A note of a production issue has at most 1000 characters, with a warning where it is typed.
- Irreversible operations are confirmed on each unit.
- Stricter reading (chapter 1.4) and password in Unicode NFC (chapter 4.2). A minor version may now refuse files that no conforming writer produces (chapter 6.2).

## [1.0.1] - Threat model, encryption answers and a stricter validator

### Added

- A threat model (chapter 4.5, informative): what integrity, signatures and encryption give and what they do not, and the bytes of the archive that nothing covers.
- Known answers of the encryption of a branch (`vectors/encryption.json`), made by an implementation written apart from the reference one, and a vector with those encrypted branches.
- A table of the rules and the vectors that show them (chapter 9), checked by a test.
- Conformance vectors for rules that had none: structure of the archive, entries, names, roots, integrity record, versions, branch records, references, signatures, optional records and limits.
- Informative notes on the local headers and the password of an encrypted branch, and more open points.

### Fixed

- `validate.py` accepted a boolean as a size of `integrity.json` or as a `schema`, a negative `artifact_version`, a `created`, `modified` or seal `reason` that is not a text, and versions written with digits outside ASCII.
- `validate.py` did not check the types of the members of the optional records as their schemas state them.
- `validate.py` refused a file whose comment holds the signature of an end record, and ended with a traceback on a record nested very deeply.
- `validate.py` reported `021` besides `015` for a `branch.json` that cannot be read.
- The note of the manifest about the encryption vectors was out of date, and the local `dist/` folder of releases was not ignored by git.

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
