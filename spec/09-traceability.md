# 9. Rules and their vectors (informative)

Each rule of the specification that a file can break, or that says a file must open, with the vectors of `vectors/vectors.json` that show it. The code is the one of chapter 5; `-` means the file opens without it.

## 1.2 Structure

| Rule | Code | Vectors |
| --- | --- | --- |
| Nothing after the end record; a whole archive | `007` | `data-after-end`, `truncated`, `comment-with-a-second-directory` |
| Not split over disks | `007` | `several-disks` |
| No ZIP64 | `005` | `zip64-extra`, `zip64-extra-local`, `zip64-locator` |
| Central directory where the end record says, no spare bytes | `007` | `spare-bytes-in-directory` |

## 1.2 Entries

| Rule | Code | Vectors |
| --- | --- | --- |
| Deflate only, no ZIP encryption | `006` | `stored-method`, `zip-encryption`, `strong-encryption` |
| General purpose flags | `008` | `flags` |
| UTF-8 names and flag | `001` | `name-without-utf8-flag` |
| No link, device or special entry | `003` | `symbolic-link`, `device-entry` |
| No directory entry | `004` | `directory-entry`, `directory-attribute` |
| No name twice | `002` | `duplicate-name`, `duplicate-name-not-ascii` |
| Lower-casing is the full mapping: a capital sigma at the end of a word is not the other small sigma | - | `name-with-a-final-sigma` |
| Local header name | `007` | `local-name-mismatch` |
| Nothing after the compressed data (version 1.2) | `033` | `data-after-stream`, `data-after-stream-of-a-record` |
| Name rules | `001` | `parent-path`, `backslash`, `reserved-name`, `reserved-superscript`, `trailing-dot`, `trailing-space`, `name-not-nfc`, `name-too-long`, `colon`, `control-character`, `empty-part`, `leading-slash` |

## 1.3 Canonical JSON

| Rule | Code | Vectors |
| --- | --- | --- |
| A reader accepts a record that is not canonical | - | `not-canonical` |

## 2.1 to 2.4 Entries, records, integrity

| Rule | Code | Vectors |
| --- | --- | --- |
| Allowed roots | `009` | `outside-roots`, `file-under-docs`, `bad-segment` |
| `project.json` there | `009` | `no-project-json` |
| A project that keeps every rule | - | `minimal`, `two-branches` |
| `project.json` readable and shaped | `015` | `project-not-json`, `bad-format-version`, `version-with-other-digits`, `empty-id`, `long-id`, `empty-name`, `schema-not-integer`, `schema-with-a-point`, `created-not-text`, `no-branches` |
| `null` in an optional member is read as absent | - | `null-in-optional-members` |
| `null` in the place of a list or of a text | `015` | `reference-list-null`, `text-null` |
| Versions of the file and of the record | `013` | `newer-major`, `older-major`, `newer-schema`, `newer-container` |
| Newer minor and patch are read | - | `newer-minor`, `newer-patch`, `future-minor` |
| `integrity.json` there, complete and true | `010` | `no-integrity`, `wrong-digest`, `unlisted-entry`, `integrity-algorithm`, `integrity-missing-entry`, `integrity-lists-itself`, `integrity-size-differs`, `integrity-size-not-integer` |
| CRC and size of an entry | `007` | `crc-mismatch`, `size-mismatch` |
| Index of branches against the file | `015` | `not-in-index` |
| `branch.json` there and valid | `015` | `branch-record-missing`, `branch-record-not-json`, `branch-folder`, `branch-app-empty`, `branch-format-not-a-version`, `branch-format-other-digits`, `branch-hash-malformed`, `branch-schema-zero`, `branch-schema-not-integer`, `reference-negative-version`, `reference-list-null` |
| Branch format and record versions | `024` | `branch-schema` |
| Newer branch minor is read | - | `newer-branch-minor` |
| Content hash of a branch | `016` | `branch-hash` |
| Identifier taken as it is | - | `old-identifier` |
| Unknown branches, `x-` folders and members | - | `unknown-branch-and-extension`, `unknown-members` |
| References between branches | `018` | `dangling-reference`, `reference-to-itself`, `reference-bad-hash`, `reference-no-artifact` |
| Out of date data | `019` | `stale-reference` |
| Audit log | - | `audit-log` |

## 3 Shared and optional records

| Rule | Code | Vectors |
| --- | --- | --- |
| `common/meta/meta.json` | `015` | `meta-and-documents`, `bad-meta`, `meta-bad-license`, `meta-bad-url`, `meta-tags-not-a-list`, `meta-revision-not-text`, `meta-schema-not-integer` |
| Document index | `015` | `bad-document-index`, `plain-text-title`, `translation-same-language`, `translation-of-itself`, `translation-without-lang`, `newer-document-kind-and-language`, `document-kind-mismatch`, `document-listed-twice`, `document-index-not-a-list`, `document-kind-empty` |
| Import report | `015` | `origin-report`, `bad-origin-report`, `report-reason-not-text` |
| Attachments | `015` | `attachments`, `attachment-in-parts`, `attachments-without-index`, `attachments-without-schema`, `attachments-newer-schema`, `danger-not-a-text`, `attachment-url-with-user`, `attachment-size-differs`, `component-two-names`, `component-not-an-object`, `attachment-inside-bad-url` |
| Address of an attachment | `015` | `attachment-url-longest`, `attachment-url-too-long`, `attachment-url-with-at-later`, `attachment-url-without-host`, `attachment-inside-url-with-user` |
| Identifier of an attachment (version 1.2) | `032` | `attachment-in-parts-other-content`; a link gets none: `attachment-link` |
| Job of `manufacturing` | - | `manufacturing-job` |
| Program record | - | `program-record` |
| Outline of a board with cutouts and keep-outs (`outline2d` version 2) | - | `outline-with-cutouts` |

## 4 Security

| Rule | Code | Vectors |
| --- | --- | --- |
| Signatures that verify, and without the key | - | `signed`, `signed-without-key`, `signed-newer-members` |
| A signature that does not verify | `021` | `broken-signature`, `signature-value-upper-case`, `project-signature-stale-index` |
| A required signature | `022` | `signature-required`, `project-signature-required`, `signature-required-key-unknown`, `unknown-algorithm-required` |
| The four conditions of the verification (also `vectors/signatures.json`) | `021` | `signature-s-not-reduced`, `signature-r-small-order`, `signature-r-not-canonical`, `signature-needs-cofactor` |
| An integer that no double holds, in a signed record | `021` | `signed-integer-exact`, `signed-number-with-a-point`, `signed-integer-not-exact`, `signed-integer-not-exact-long` |
| Unknown algorithm is not judged | - | `unknown-signature-algorithm` |
| What the project signature covers | - | `project-signature-scope` |
| An encrypted branch opens without its key | - | `encrypted-branch` |
| The encryption itself (`vectors/encryption.json`) | - | `encrypted-known-password` |
| Record of the encryption (also `record_cases` of `vectors/encryption.json`) | `031` | `encryption-smallest-cost`, `encryption-largest-cost`, `encryption-unknown-algorithm`, `encryption-without-parameters`, `encryption-unknown-derivation`, `encryption-memory-too-small`, `encryption-memory-too-large`, `encryption-work-too-large`, `encryption-no-passes`, `encryption-too-many-lanes`, `encryption-cost-as-text`, `encryption-salt-not-digits`, `encryption-salt-upper-case` |
| Shape of an encrypted file | `031` | `encrypted-file-too-short`, `encrypted-file-other-version` |
| Seal | - | `sealed` |

## 5 Limits

| Rule | Code | Vectors |
| --- | --- | --- |
| Entries | `011` | `too-many-entries` |
| Size of an entry, by its place | `011` | `too-large`, `data-entry-too-large` |
| Total size | `011` | `total-too-large` |
| Records, `integrity.json`, audit log | `011` | `branch-record-too-large`, `optional-record-too-large`, `integrity-too-large`, `audit-log-too-large` |

## 6, 10 and the branches of manufacture (version 1.1)

| Rule | Code | Vectors |
| --- | --- | --- |
| Branches `code` and `firmware` with inventory | - | `code-and-firmware` |
| Image of the size and hash announced, step naming an image | `015` | `firmware-image-differs`, `firmware-step-unknown-image` |
| A provisioning step holds no value | `015` | `firmware-provision-with-value` |
| `assembly` record | `015` | `assembly`, `assembly-unknown-part` |
| `test` record | `015` | `test-plan`, `test-limits-crossed` |
| A lot, signed | - | `production-lot` |
| Operator and station are codes | `015` | `production-operator-name` |
| Serial once, lot and project identifiers | `015` | `production-duplicate-serial`, `production-other-project` |
| Signature of a lot | `021` | `production-lot-signature-broken` |
| `product` record | `015` | `product`, `product-missing-file` |
| `common/release.json` | `015` | `factory-package`, `return-package`, `release-branch-absent` |
| Sources leave only when marked, or in the `developer` profile | `015` | `package-sources-marked`, `package-developer-sources`, `package-code-not-marked`, `package-cad-not-marked`, `package-origin-not-marked` |
| ELF images of a package without symbols and debug sections | `015` | `package-elf-stripped`, `elf-symbols-outside-package`, `package-elf-symbols`, `package-elf-debug` |
| A note of a lot is short | `015` | `production-note-short`, `production-note-long` |

## 1.4 Stricter reading (version 1.1)

| Rule | Code | Vectors |
| --- | --- | --- |
| Method, flags, CRC and sizes of the local header | `007` | `local-header-method`, `local-header-flags`, `local-header-crc`, `local-header-size`, `local-header-compressed-size`, `local-zero-without-descriptor` |
| Data descriptor | `007` | `data-descriptor`, `data-descriptor-without-signature`, `data-descriptor-wrong` |
| Entries do not overlap | `007` | `entry-holding-a-record`, `entries-overlap` |
| A member name once in an object | `015`, `010` | `same-key-in-two-objects`, `duplicate-key-project`, `duplicate-key-integrity`, `duplicate-key-branch` |
| No half of a surrogate pair | `015` | `surrogate-pair`, `surrogate-half` |
| Numbers in the range of a double | `015` | `largest-number`, `number-too-large`, `integer-too-large` |
| Nesting of at most 128 levels | `015` | `nesting-128`, `nesting-129` |
| No byte order mark | `015`, `010` | `byte-order-mark-project`, `byte-order-mark-branch`, `byte-order-mark-integrity` |
| The end of a pattern is the end of the text | `015` | `production-operator-line-feed` |

## 4.6 What signatures cover (version 1.1)

| Rule | Code | Vectors |
| --- | --- | --- |
| A branch signature names its project | `021` | `signed-branch-names-project`, `signed-branch-other-project` |
| A project signature covers `branch.json` | `021` | `record-hash-signed`, `record-hash-unsigned`, `record-hash-changed` |

## 1.5, 3, 4.7 and 10.8 (version 1.2)

| Rule | Code | Vectors |
| --- | --- | --- |
| Names that some systems cannot hold or that mislead | `027` | `name-for-windows`, `name-turned-round`, `name-invisible`, `name-filler`, `file-and-folder` |
| Names in any script are fine | - | `name-in-any-script` |
| Name of an attachment that not every program takes | `027` | `attachment-name-unsafe` |
| Preview of the project | `030` | `preview`, `preview-missing`, `preview-other-kind`, `preview-active`, `preview-too-large`, `preview-not-a-name` |
| An extension says what it is, and is not judged | - | `extension-described`, `extension-record-not-judged` |
| Extensions under the project signature | `029` | `extensions-signed`, `extensions-unsigned`, `extensions-changed`, `extensions-added`, `extensions-removed`, `extensions-of-somebody-else` |
| Test firmware that is in `firmware` | `028` | `test-firmware-unknown` |
| Results that agree with the plan | `028` | `lot-agrees`, `lot-pass-without-step`, `lot-pass-outside-limits`, `lot-unknown-step`, `lot-failed-unit`, `lot-of-another-plan`, `lot-pass-without-test`, `lot-of-another-plan-without-test`, `lot-pass-without-number`, `lot-pass-number-as-text` |
| The last result of each step counts | `028` | `lot-last-result-fails`, `lot-last-result-passes` |
| Programmed images that are those of `firmware` | `028` | `lot-other-image`, `lot-of-other-images`, `lot-pass-not-verified` |
| Manuals that are in the file | `028` | `manual-missing`, `manual-left-out-of-a-package` |

## 2.8 Writing (version 1.2)

The cases of `vectors/writing.json` (chapter 11.3).

| Rule | Cases |
| --- | --- |
| Own and shared branches only (`017`) | `write`, `write-shared-branch`, `refuse-other-program`, `refuse-create-other-program`, `refuse-create-other-docs` |
| Everything else is kept | `write-keeps-unknown`, `write-delete-file`, `write-leaves-derived-data` |
| Seals, majors, encrypted branches (`020`, `024`, `023`) | `refuse-sealed-project`, `refuse-sealed-branch`, `refuse-newer-major`, `refuse-clear-over-encrypted` |
| A newer minor keeps its number | `write-keeps-newer-minor`, `write-keeps-format-version` |
| Nothing is written over what is damaged or cannot be read (`010`, `015`) | `refuse-damaged-project`, `refuse-unreadable-record` |
| Signatures that no longer hold go | `write-drops-signatures`, `write-updates-record-hash` |
| References to a branch that left (`020`) | `remove-branch`, `remove-branch-named-by-encrypted`, `refuse-remove-named-by-sealed` |
| A branch that is not there is not removed (`015`) | `refuse-remove-absent` |
| A new branch | `write-new-branch` |
| Names (`001`) | `refuse-bad-name`, `refuse-name-not-portable` |

## Without a vector

| Rule | Why |
| --- | --- |
| Central directory above 64 MiB (`011`) | The file would be very large |
| Entries that inflate past a limit while announcing less (`007`, `011`) | Shown only in part by `size-mismatch` |
| Time and memory budget (`012`) | A property of the reader, not of a file |
| Writing rules: `014`, `025`, `026` | They need a disk that fails, another program or a key; the tests of an implementation cover them |
| Taking out or showing an awkward name (1.5), limit of pixels of a preview (3.1) | Behaviour of a program, not of a file |
| Reading an encrypted branch with a wrong password or without one (`023`) | An operation of a reader; `vectors/encryption.json` gives the right answers |
| Order of the password forms (4.2) | An operation of a reader; `password_cases` of `vectors/encryption.json` |
| Confirmation of each fuse on each unit, warning where a note is typed, removal of source paths kept as program text | Behaviour of a program, not of a file |
| A record of encryption refused when decrypting (`015`, 4.2) | An operation of a reader; `record_cases` of `vectors/encryption.json` |
| An attachment that is not its identifier refused when it is handed over (`015`, 3.4) | An operation of a reader; opening the file gives `032` |
