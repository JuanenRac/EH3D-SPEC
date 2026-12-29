# 3. Shared branches and optional records

Every record of this chapter is optional. When one is present it MUST be valid, or the finding is `015`. Records of an encrypted branch are not checked. A record above 16 MiB refuses the file (`011`, chapter 5).

A **text** in several languages is an object whose keys are languages and whose values are strings. The languages of this version are `en`, `es`, `de`, `fr`, `it`, `ja`, `zh` and `pt-PT`. A reader MUST ignore a key it does not know, so that a minor version can add a language; a writer of version 1.0 adds only these eight and keeps the others. A non-empty text MUST have `en`, and the text of a known language MUST NOT contain control characters other than a line feed.

An **address** starts with `http://` or `https://` in lower case and has no white space (that of Unicode, U+00A0 included) and no control character. Its length is measured in bytes of UTF-8, and a writer keeps every address of this specification within 2048. Its **host part** goes from the `//` to the first `/`, `?` or `#`, or to the end; a writer does not leave it empty.

## 3.1 common/meta/meta.json

Schema: `schemas/meta.schema.json`. Title and description (texts), authors `{name, contact?}` (the name not empty), licence (SPDX identifier or expression: letters, digits, space, `.-+()`, 1 to 128), tags, revision, customer, standards, materials, links `{title, url}` where the title is a text by language and `url` is an address; a reader does not judge its length.

**Preview** (version 1.2). `preview` is optional: the name inside `common` of one picture of the project, for a list of files. It is under `preview/`, is `png`, `jpg`, `jpeg` or `webp` with content of that kind, and has at most 2 MiB. A `preview` that breaks this is taken as absent, with the **warning** `030`: a file made before 1.2 may have a member of that name with another meaning. SVG is not allowed: it can hold scripts and links. A writer SHOULD make it at most 1024 pixels wide and high. A reader MUST decode it as hostile data, with a limit of its own on the pixels, and MUST NOT need it for anything else. Nobody promises that the picture shows the current design.

The picture is in clear in `common` and can show what another branch hides. A program that encrypts a branch (4.2) while there is a `preview` MUST tell the person and offer to remove it. The same holds for a package (10.1).

`common` MAY hold other files (a passport, notes). Their formats are not fixed by this version.

## 3.2 docs/<name>/index.json

Schema: `schemas/doc-index.schema.json`. Each document: `path` (a safe name of a file of that branch), `kind`, `title` (a text by language, required), `lang?` (a language), `translation_of?`. The kinds of this version MUST agree with the extension: `markdown` (md), `pdf`, `image` (png, jpg, jpeg, webp, svg), `text` (txt), `report` (json). A reader MUST ignore a kind it does not know (the document stays listed and its kind is not compared with its extension) and a `lang` it does not know. A path is listed once. `translation_of` names another document of the index, never the document itself; when both documents state a `lang`, the two MUST differ.

## 3.3 <branch>/origin/report.json

Schema: `schemas/conversion-report.schema.json`. A program that imports a file of another format SHOULD keep the original under `origin/` in its own branch and write this report: `source {format, name, sha256, size}`, `converter {name, version}` (all six members required), `original?` (the full name inside the branch, starting with `origin/`), `read`, `not_read`, `export_losses` (lists of `{item, count, reason?}`). When `original` is present, that file MUST be in the branch with the announced size and hash, and `source.name` and `converter.name` MUST NOT be empty.

## 3.4 The attachments branch

`attachments/` is shared. Format `1.0`; a program that handles attachments MUST read every 1.x and refuse another major (`024`).

```
attachments/branch.json
attachments/index.json
attachments/blobs/<sha256>/00000, 00001, ...
```

Schema: `schemas/attachment-index.schema.json`. The index MUST exist whenever the branch exists (`015`). Its member `schema` is optional: absent means 1, and any other value is `015`.

* The identifier `sha256` is listed once. It is the SHA-256 of the whole content: that of the file inside, or, for a link, that of the document the address must give. A writer that does not have the document or its hash MUST NOT make the link; it never downloads the document to learn it. When the document of a link is put inside, the identifier stays the same.
* A file inside whose parts together are not the content of its identifier is the **warning** `032`, reported when the index is valid. The identifier of a link cannot be checked without its document, so a reader reports nothing about it. The official example of version 1.1 gave the SHA-256 of the address: such a link still opens, but no document passes the check below. A writer keeps the identifier of a link it does not change.
* A program that is given the document of a link by a person, or downloads it after a person agrees, MUST compare its SHA-256 with the identifier before it says that it is the one attached, puts it inside or opens it, and refuse it when they differ (`015`).
* Before a program hands over, opens or extracts a file inside it MUST compare the SHA-256 of the whole content with the identifier, and refuse it when they differ (`015`). It MUST NOT leave a file on the disk that did not pass.
* `name` is the name the person sees and takes the file out with. It is not empty, `.` or `..`, has no `/` and no `\`, and is at most 150 bytes of UTF-8 (`015`). A writer MUST also give a **safe** one: without control characters, without the characters of rule 1 of chapter 1.5, the joiners U+200C and U+200D, `:`, `,` and `;`; not starting with `-`, `.` or white space, not ending in `.` or white space; and whose stem is not a device name (1.2, and `COM0` and `LPT0`). A name that is not safe is the **warning** `027` since 1.2, and rules 4 and 5 of 1.5 apply to it. Programs built on EH3D-COMMON up to 0.5.5 report it as `015`. `title`, when present, is a text by language.
* `storage` is `inside` or `link`. A link has an `url`; a file inside MAY have one, that of the place it came from. In both an `url` is an address of at most 2048 bytes, without a user or password: its host part has no `@` (`015`). An `@` later in the address is allowed.
* An attachment inside is stored in parts of 32 MiB by default (a part is never above 256 MiB), numbered with five digits from 0. The sizes of the parts MUST add up to `size`; with one part its hash MUST equal the identifier (`015`).
* `kind`: `pdf`, `markdown`, `text`, `image`, `report`, `office`, `project`, `cad`, `video`, `audio`, `archive`, `other`. A reader MUST treat an unknown kind as `other`.
* `danger`, optional, says why the file is dangerous: `executable`, `script`, `macros`, `archive` or `active-content`. A reader MUST treat a file with a word it does not know as dangerous.
* `added`, optional, is when the file was attached, as the writer wrote it (RFC 3339 recommended). It is information only.
* `components` links it to parts of a design. Each link names exactly one of `reference` (compared without case), `value` (exact) or `part_number` (without case); `manufacturer` goes only with `part_number`. Each text is at most 256 bytes, is not empty and is not only white space, and has no control character; a reader reports an empty or longer one as `015` and SHOULD accept the others. A link with none of these but with unknown members is kept.
* At most 10000 attachments, and 10000 links each. One attachment is at most 1 GiB by default (a program MAY change that limit).

A program MUST NOT run, open or download anything by itself. A file that is dangerous or of an unknown kind (decided from the record and again from the name and content) is extracted or opened only after a person agrees.

## 3.5 common/release.json (version 1.1)

What a package made for manufacture is, and what it was made from: chapter 10.2.

## 3.6 x-<name>/extension.json (version 1.2)

Schema: `schemas/extension.schema.json`. An extension MAY say what it is, so that a program that does not know it can tell the person whose data it is: `schema` (1), `name` (a text by language), `description?` (a text), `vendor?`, `version?`, `homepage?` (an `http` or `https` address).

It is **never** a finding: a record that is not valid is taken as absent, because the content of an extension is not judged. It is what the extension says of itself, not a proof. A program MUST NOT open the address by itself.
