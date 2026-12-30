# 1. Conventions and the ZIP container

This is part of the `.eh3d` 1.2 specification. The normative language is English. Text of this specification is licensed CC BY 4.0 (`LICENSE-DOCS`).

## 1.1 Words

**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** are used as in RFC 2119 and RFC 8174, only when written in capitals.

A **reader** opens a file. A **writer** creates or changes one. A **program** is a reader or a writer of the suite or of anybody else. A **refusal** means the file (or the operation) is not accepted, with a diagnostic code `EH3D-PKG-NNN` (chapter 5). A **finding** is a diagnostic reported for a file that was opened.

What an implementation supports is said in levels, and chapter 11.1 says how each one is shown:

* a **core reader** applies chapters 1, 2 and 5, and of chapter 4 what a reader without keys needs: a signature is unchecked, an encrypted branch is not read, and 4.4;
* a **core writer** is a core reader that also creates or changes files: it applies the writing rules (1.2, 1.3, 1.5, 2.6, 2.8 and the seals of 4.3), keeps within the limits of chapter 5, writes `project.json` and `integrity.json`, and copies byte for byte every entry it does not change;
* the parts **shared** (chapter 3), **signatures** (4.1, 4.6, 4.7), **encryption** (4.2) and **manufacture** (chapter 10 and the branches of 6.6) are added to either;
* a **branch reader or writer** also applies the chapter of each branch it reads or writes (chapter 7 lists them). Changing the content of a branch of a program needs a writer of that branch.

## 1.2 The file

A project is one file whose name ends in `.eh3d` (a reader SHOULD compare the extension without regard to case). It is a ZIP archive with the following restrictions. Nothing in the file is ever executed, and a reference inside the file never points outside it.

### Structure

1. The archive MUST end with the end-of-central-directory record; no byte may follow it (`007`).
2. The archive MUST NOT be split over several disks (`007`) and MUST NOT use ZIP64 records or extra fields (`005`). The extra field of an entry (tag 1) is looked for in the central directory and in the local header; a reader takes each of the two as a list of blocks of a tag, a length and that many bytes, and fewer than four bytes left at the end are no block.
3. The central directory MUST be where the end record says, MUST hold exactly the number of records it announces and MUST leave no spare bytes (`007`).
4. Every local header offset MUST be before the central directory (`007`).

### Entries

1. An entry MUST use method 8 (deflate). Stored entries and every other method are refused (`006`). Encrypted entries (general purpose bits 0 or 6) are refused (`006`).
2. The general purpose flags MUST be a subset of `0x0808` (bit 11, UTF-8 name, and bit 3, data descriptor) (`008`).
3. A name that is not ASCII MUST set the UTF-8 flag, and every name MUST be valid UTF-8 (`001`).
4. An entry MUST NOT be a symbolic link, a device or another special file (Unix host, file type other than regular or directory) (`003`), and MUST NOT be a directory entry (name ending in `/`, or directory attribute) (`004`).
5. A name MUST NOT appear twice, comparing names after Unicode NFC and lower-casing (`002`). Lower-casing is the full mapping of the Unicode Standard, the same in every language of the computer.
6. The name in the local header of an entry MUST be, byte for byte, the name in its central directory record (`007`).
7. The compressed data of an entry ends with the last byte of its deflate stream, and the compressed size counts nothing else. Bytes after the stream but inside that size are no part of the project: a reader MUST NOT use them, and since 1.2 they are the **warning** `033`, which names what the finding of 1.5 names, and nothing for `project.json` and `integrity.json`. A writer MUST NOT write them, and leaves them out of an entry that it copies: the content of the entry stays the same. The unused bits of the last byte of the stream are not judged.

(Informative.) A reader takes the size, the method and the CRC of an entry from the central directory. Since 1.1 the method, the flags, the CRC and the sizes of the local header are compared too (1.4); a ZIP writer gives both the same values. Extra fields other than ZIP64 and the comment are not interpreted. The end record that rule 1 names is the last one whose comment length reaches exactly the end of the file: bytes inside a comment that look like another end record, or like another central directory, are not one. Chapter 4.5 says what nothing covers.

### Names

A name (`001` when broken):

* is not empty, is at most 240 bytes of UTF-8, is in Unicode NFC;
* does not start or end with `/`, and has no empty, `.` or `..` part;
* has no `\`, no `:`, no control character;
* has no part ending in a dot or a space;
* has no part whose stem (the text before the first dot, trailing spaces removed, in any case) is `CON`, `PRN`, `AUX`, `NUL`, `CONIN$`, `CONOUT$`, `COM1` to `COM9` or `LPT1` to `LPT9` (the digits 1, 2, 3 also in superscript).

### Entry order and reproducibility

A writer SHOULD write the data entries sorted by the bytes of their names, then `project.json`, then `integrity.json`; with host system Unix, default permissions, the DOS time 1980-01-01 00:00:00, no extra fields and no comment. The same content then gives the same bytes. A reader MUST NOT depend on the order, the times or the permissions. Encrypted branches (chapter 4) are not reproducible.

## 1.3 Canonical JSON

The records `project.json`, `branch.json`, `integrity.json` and the lines of `audit/log.jsonl` MUST be written as canonical JSON:

* RFC 8785 (JSON Canonicalization Scheme): object keys sorted by their UTF-16 code units, no insignificant space, numbers in the ECMAScript form, minimal string escapes, other control characters as `\u00xx` in lower case;
* an integer that no IEEE 754 double holds exactly MUST NOT be written;
* the file is the canonical text followed by one line feed, without byte order mark.

A reader accepts any valid JSON in these records and MUST NOT refuse a file only because a record is not canonical. The other JSON files inside branches (program records, reports) are not required to be canonical; chapter 7 states how each is written.

## 1.4 Stricter reading (version 1.1)

These rules make a 1.1 reader refuse, or report, files that no conforming writer of 1.0 produces (chapter 6.2).

1. The method, the general purpose flags, the CRC and the two sizes of a local header MUST be those of the central directory record (`007`). With the data descriptor (bit 3) the CRC and both sizes of the local header are all zero, or all those of the central record, and the descriptor that follows the data (32 bit values, with or without its signature `PK\x07\x08`) states those of the central record (`007`).
2. The local records of two entries (header, name, extra field, data and descriptor) MUST NOT overlap, and none may reach into the central directory (`007`).
3. In every JSON record of this specification a reader MUST treat as invalid: a member name twice in one object, an escape that is half of a surrogate pair, a number that overflows an IEEE 754 double, and nesting deeper than 128 levels (the outermost object or array is level 1). The code is the one the record already has for being invalid (`015`; `010` for `integrity.json`; `021` for the `signature.json` of a lot). The audit log is a history and is not judged.

Version 1.2 writes down two things that follow from the rules of 1.1:

4. A JSON record that starts with a byte order mark (`EF BB BF`) is invalid, with the code of rule 3. A reader MUST NOT remove the mark and go on. (Informative: some text decoders remove it without saying so, for example `TextDecoder` of a browser unless `ignoreBOM` is set.)
5. The patterns of the schemas are those of ECMA-262 without flags for lines: `$` is only the end of the text. A text with a line feed after what the pattern allows does not fit. (Informative: in Python and in Perl `$` also matches before a last line feed.)

## 1.5 Names that every system can hold (version 1.2)

The name rules of 1.2 leave names that some computers cannot create, or that show a person something else than what they are. A file that has them opens; the finding is the **warning** `027`.

1. A name is **awkward** when it holds one of `<`, `>`, `"`, `|`, `?`, `*`; a character that turns the direction of the text (U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069); or one that is not seen or that breaks a line (U+200B, U+2028, U+2029, U+2060 to U+2065, U+FEFF, the soft hyphen U+00AD, the fillers U+115F, U+1160, U+3164 and U+FFA0, U+180E, and the tags U+E0000 to U+E007F). The joiners U+200C and U+200D are not awkward: some languages need them.
2. A name is also awkward when it is the folder of another entry, compared as in rule 5 of 1.2: `x-a/part` with `x-a/Part/one.txt`. No disk holds a file and a folder of one name.
3. A writer MUST NOT add an awkward name, and SHOULD refuse it with `001`. It keeps those that are already there, like everything it does not own.
4. A program that takes entries out to a disk MUST change an awkward name or leave the entry out, and MUST tell the person. It MUST NOT let two entries end in one file.
5. A program that shows an awkward name MUST make the characters of rule 1 visible, for example as `\u202e`.

6. The name of an attachment is not the name of an entry and has its own rule (3.4), with the same warning.

The finding names the branch or the `x-` folder of the entry, and nothing for `audit/`.
