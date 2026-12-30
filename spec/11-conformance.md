# 11. Conformance

Added in version 1.2. How an implementation shows what it does, and how it says so.

## 11.1 Saying what is supported

A program that says it supports `.eh3d` MUST state the version of this specification and which of these it is:

| Claim | What it takes |
| --- | --- |
| **core reader** | Every vector of `vectors/vectors.json` with an empty `parts` gives the result listed (11.2) |
| **core writer** | A core reader that also passes every case of `vectors/writing.json` (11.3) |
| **shared**, **signatures**, **manufacture**, **encryption** | Added to a core reader: also the vectors whose `parts` are among those it has |
| **signatures**, besides | Every case of `vectors/signatures.json` |
| **encryption**, besides | Every case of `vectors/encryption.json` |
| **reader or writer of a branch** | The above, and the chapter of each branch it names |

| Part | Chapters |
| --- | --- |
| `shared` | 3, and the names of attachments |
| `signatures` | 4.1, 4.6, 4.7. Without it a signature is unchecked, and `022` when it is required |
| `encryption` | 4.2. Without it an encrypted branch is `023` when it is read, and `031` is not reported |
| `manufacture` | 10 and the branches `code`, `firmware`, `assembly`, `test`, `production`, `product` |

A program that signs, or that encrypts, says so apart: no vector shows a writer doing it. A program that only shows a project, and passes less than the vectors of a core reader, MUST NOT call itself a reader of `.eh3d` without saying what it leaves out. Passing the vectors shows agreement on these cases; it is not a proof of security.

## 11.2 Reading

`vectors/vectors.json` lists for each file: `file`, `description`, `sha256`, `open` (`ok`, or the code of the refusal), `findings` (`[code, branch]`, the branch `null` for the project) `parts` (what a reader needs besides the core to give that result) and `options` (`pubkey`: the key `vectors/test-key.pub` is given; `require_signed`; `require_project`).

An implementation of an earlier minor does not report the codes that were added later: chapter 9 shows the version of each rule.

`tools/compare_reader.py PROGRAM` runs them all, and `tools/compare_reader.py PROGRAM core,shared` those of the parts named.

`vectors/signatures.json` is apart because its cases have keys of their own: each has `public_key`, `message` and `signature` in hexadecimal, and `valid`, the answer of the verification of 4.1. `vectors/encryption.json` has `cases` (known answers), `password_cases` (what a typed password opens) and `record_cases`: an `encryption` member and whether it is `accepted` when decrypting, or the `code`.

## 11.3 Writing

The rules of chapter 2.8 are about a change, so each case of `vectors/writing.json` has a project before, an operation, and either the project after or the code of the refusal:

| Member | Meaning |
| --- | --- |
| `before` | The file to change. It MUST NOT be changed by a refused operation. |
| `operation.do` | `write` (the files of a branch) or `remove` (a whole branch with its references) |
| `operation.branch`, `app`, `app_version`, `format` | The branch, and the program that writes it with the format it handles |
| `operation.files` | Names inside the branch and their bytes in hexadecimal. Files that are not named stay. |
| `operation.delete` | Optional names that go |
| `operation.modified` | The time to write in `modified` |
| `after` | The expected project. It is compared entry by entry, not as an archive: compression and order may differ. |
| `refused` | The expected code |

`tools/compare_writer.py PROGRAM` runs them all. It calls `PROGRAM write-case BEFORE OPERATION.json AFTER`; the program writes AFTER and exits 0, or prints the code, writes nothing and exits with another number. `tools/write.py` is a small writer that passes them.

## 11.4 Answers for other programs

`registry/registry.json` holds the names and codes of chapters 5 and 7 for programs. The text of the chapters is what counts; a test keeps both equal.

`tools/validate.py --json` prints one object: `specification`, `open`, `pass`, `findings` (list of `{code, level, branch}`, `level` `error` or `warning`) and, when the file is refused, `detail`. Members may be added.
