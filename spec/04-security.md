# 4. Security

Integrity is always on (chapter 2). Everything below is optional and off unless a person or a setting asks for it.

## 4.1 Signatures

The algorithm of this version is Ed25519 (RFC 8032) with the strict verification written below.

```json
{"algorithm":"ed25519","key_id":"ed25519:<32 hex>","value":"<128 hex>"}
```

`key_id` is `ed25519:` and the first 32 hexadecimal digits of the SHA-256 of the 32 byte public key.

The signed message is a label, a line feed, and the canonical JSON (without trailing line feed) of the whole record **without** its `signature` member, unknown members included:

| Record | Label |
| --- | --- |
| `branch.json` | `eh3d-branch-signature-v1` |
| `project.json` | `eh3d-project-signature-v1` |

"Unknown members included" means at any depth, those of `seal`, `encryption` and `depends` too.

A record with an integer that no double holds exactly has no canonical form: it cannot be signed and a signature on it is invalid. An integer is here a number written without a point and without an exponent, of any length; a number written with one of them is read as the nearest double, as RFC 8785 does. A reader that judges signatures MUST see the numbers as they are written: a library that gives only doubles (`JSON.parse`) has already rounded `9007199254740993`, and the signature would look valid.

**Verification.** With the 32 bytes *A* of the public key, the message *M*, and the 64 bytes of the signature taken as *R* (the first 32) and *S* (the last 32, little endian), a signature is valid only when all of these hold:

1. *S* is less than the order of the group, L = 2^252 + 27742317777372353535851937790883648493.
2. *A* and *R* are canonical encodings of points of the curve: the number in the low 255 bits is less than p = 2^255 - 19, there is a point with that coordinate, and the sign bit is not set when the other coordinate is 0.
3. Neither *A* nor *R* is a point of small order: eight times the point is not the neutral point. A point that only has a part of small order is not refused for it.
4. [*S*]*B* = *R* + [*k*]*A*, with *k* the SHA-512 of *R*, *A* and *M* as bytes, little endian, modulo L. This is the equation **without** the cofactor: the one multiplied by 8, which RFC 8032 also allows, accepts more signatures and MUST NOT be used. A verification in batches, which may use it, does not decide.

It is the same to compute [*S*]*B* - [*k*]*A*, encode it and compare its 32 bytes with *R*, after rules 1 to 3. A signature made as RFC 8032 says, with a key made that way, passes all of them; the difference is only in signatures made to be judged in two ways. `vectors/signatures.json` has a case of each kind.

(Informative.) What was seen by running those cases: OpenSSL 3.2.4 and 4.0.3 apply rules 1 and 4 and refuse an *R* that is not canonical, but accept an *A* or an *R* of small order, and an *A* that is not canonical. Node.js 26.6.0, by `crypto.verify` and by WebCrypto, gave the answer of every case. By its source, `verify_strict` of ed25519-dalek 2.2.0 applies rules 1, 3 and 4 and refuses an *R* that is not canonical, and accepts an *A* that is not. A program over a library that does not apply a rule adds the check: rule 2 for *A* needs only a comparison of bytes, and the few points of small order can be a list.

A reader that judges signatures MUST apply:

* A branch signature covers the branch only if `branch` equals the folder and `content_hash` equals the computed branch hash; otherwise it is invalid.
* A project signature is valid only if the index matches the file: it states every non-extension branch with its current hash and nothing else.
* Status is one of unsigned, valid, invalid, unknown key, unchecked (no key available, or integrity not verified). Invalid is finding `021`. When a signature is required, unsigned, unknown key and unchecked are finding `022`.
* A signature whose `algorithm` the reader does not have cannot be judged: its status is unknown key, also when the reader has a key of that `key_id`, and never invalid for that reason. The `value` of an `ed25519` signature that is not 128 lower-case hexadecimal digits is invalid.
* A wrong signature does not stop the opening; the program decides.

A writer MUST NOT replace a signature of another key, or one that does not verify, without an explicit agreement (`026`). A writer MUST NOT sign a branch whose hash does not match. A sealed record is signed only in the two ways of 4.3.

**Keys** are kept outside every project. No key is ever stored in a file, and a program MUST NOT attach a secret key to a project (`015`). The key files of the suite are text: a header line (`eh3d-ed25519-public-v1` or `eh3d-ed25519-secret-v1`) and one line of 64 hexadecimal digits; a secret key under a password uses the header `eh3d-ed25519-locked-v1`. The key file formats are informative in this version.

A signature says who signed, not that the content is right. A requirement for a branch that is not in the file is not satisfied by its absence: a program that requires a signed branch MUST first check that the branch is there.

## 4.2 Encryption of a branch

`branch.json` stays in clear and names the method:

```json
{"algorithm":"xchacha20-poly1305","key_id":"mykey","parameters":{"kdf":"argon2id-v19","m":65536,"t":3,"p":1,"salt":"<32 hex>"}}
```

* The key is Argon2id version 1.3 of the password with the salt (16 random bytes), memory `m` KiB, `t` passes, `p` lanes. A writer uses 64 MiB, 3 passes, 1 lane by default. `m`, `t` and `p` are integers written without a point. The limits are: `p` from 1 to 16, `t` from 1 to 16, `m` from 8 times `p` to 1048576 (1 GiB), and `m` times `t` at most 4194304 (4 GiB). `salt` is 32 lower-case hexadecimal digits.
* Every file of the branch except `branch.json` is stored as `01`, a random 24 byte nonce, the ciphertext and a 16 byte tag (41 bytes more than the clear file), with XChaCha20-Poly1305.
* The associated data is `eh3d-branch-encryption-v1`, a zero byte, `xchacha20-poly1305`, a zero byte, the branch identifier, a zero byte, the name of the file inside the branch.
* A clear file is at most 256 MiB. `key_id` is at most 64 characters of letters, digits and `-_.:`. A new password has at least 12 characters.
* The hashes of `integrity.json` and of the branch cover the stored (encrypted) bytes.
* Reading an encrypted branch without the key is refused (`023`); a wrong password and a damaged file, also one that is shorter than 41 bytes or does not start with `01`, give the same answer.
* **When decrypting**, and before deriving anything, a reader MUST refuse with `015` a record it cannot use: another `algorithm`, no `parameters`, another `kdf`, or a cost or a salt that is absent, of another type or outside the limits above. It MUST NOT try with values of its own.
* **When opening the file**, that record is not an error, so that a project of a later version can still be read, copied and shared: a reader with the part `encryption` (11.1) reports the **warning** `031` for the branch, and also when one of its encrypted files is shorter than 41 bytes or does not start with `01`. The other branches are not affected, and a writer keeps the branch like any other that it cannot read. A reader does not judge `key_id` or members it does not know.
* A writer MUST NOT save a clear branch over an encrypted one (`023`). Decrypting is a separate, deliberate action.

(Informative.) The key is 32 bytes. The reference implementation gives Argon2id the UTF-8 bytes of the password as it was typed, without Unicode normalisation; since 1.1 the rule below applies. Known answers, with the salt, the cost, the nonce, the associated data and the stored bytes of each file, are in `vectors/encryption.json`, with records that are accepted or refused when decrypting (`record_cases`), and `vectors/valid/encrypted-known-password.eh3d` holds those files.

**Since 1.1** a writer gives Argon2id the password in Unicode NFC. A reader first tries the password as typed and, when that fails and its NFC form differs, tries the NFC form. A branch encrypted before is not changed; one written with a password that was not in NFC opens when the password is typed the same way. `password_cases` of `vectors/encryption.json` give both orders, and the answers that stay `023`.

Names, sizes, the number of files and the record of the branch are not hidden. This construction has had no independent review.

## 4.3 Seal

A seal `{by, at, reason?}` on the project or on a branch means read-only: a writer refuses it (`020`). It is a rule between programs.

The seal is inside what a signature covers. To make it provable, a program puts the seal and signs the record **in one write**: a seal put on a signed record removes the signature that was there (2.8, rule 5), and a record that is already sealed MUST NOT be signed later (`020`), with one exception: the export for manufacture, which writes a new file, keeps the seal of the project and signs that copy (10.1).

## 4.4 What a reader must do with a hostile file

A reader MUST treat every byte as untrusted: apply the limits of chapter 5 while decompressing, never build a path on disk from a name without the checks of chapter 1, never write over an existing file when extracting, never run, open or download anything that the file names.

## 4.5 Threat model (informative)

This section adds no rule. It says what the rules above give and what they do not, for somebody who **can change the file** and does not hold the signing keys or the password.

### What each protection gives

| Protection | Detects or prevents | Does not give |
| --- | --- | --- |
| `integrity.json` | Accidental damage; a change by somebody who did not rewrite the record | Nothing against somebody who rewrites it: it is not signed |
| Branch signature | A change of `branch.json` or of any file of the branch, by anybody without the key | See below |
| Project signature | A change of `project.json`: identifier, name, units, the list of branches and the content hash of each | See below |
| Encryption | Reading the content of the files of a branch; a changed or renamed encrypted file (the tag fails) | Hiding names, sizes, the number of files or `branch.json`; saying who wrote the file |
| Seal | A well behaved writer changing the project by mistake | Anything against somebody who edits the file |

### Limits of the signatures

* **Not covered by the project signature:** `audit/`; the folders `x-<name>/`, unless `extensions` is there (4.7); and, although the signature covers the hash of the files of each branch, **the records `branch.json`**: their `depends`, `seal` and `encryption` can be changed or removed and the project signature stays valid. The records are covered only by their own branch signature.
* Since 1.1 both gaps can be closed (4.6). **Not covered by a branch signature without `project_id`:** the identity of the project. A signed branch copied byte for byte into another project keeps a valid signature.
* **Old versions:** an earlier file, or an earlier signed branch, stays valid. Nothing in a signature says that it is the newest one, and `created`, `modified` and the times of the ZIP are not evidence.
* **Removal:** a signature can be removed. Only a program that **requires** a signature (finding `022`) notices it, and a required branch that was removed altogether has to be looked for (4.1).
* **The key:** a valid signature says that a key was used. Who holds the key, how the public key reaches the reader and what to do when a key is lost or stolen are outside this version: there is no revocation.

### Limits of the encryption

* The associated data binds each file to the algorithm, the branch identifier and its name, not to the project. An encrypted branch, with its record, can be moved to another project, and an earlier version of an encrypted file (same salt) can be put back. Only a signature shows either.
* Removing a file of an encrypted branch, or replacing the whole branch with a clear one, does not make any tag fail.
* The salt and the cost are in clear: a password can be tried offline by anybody who has the file, so its strength is the protection.
* The construction has had no independent review.

### Bytes of the archive that nothing covers

`integrity.json` covers the names, sizes and content of the entries. It does not cover the rest of the ZIP: extra fields, the comment, the fields of the local headers other than the name, bytes before or between the entries, and bytes after the end of the compressed data of an entry (since 1.2 the warning `033`, 1.2). A reader takes sizes, method and CRC from the central directory (since 1.1 a local header that states others is refused, 1.4) and ignores the rest, so two files can differ and hold the same project, and other data can travel inside one. A tool that reads the archive from its local headers instead of the central directory may see something else: use an `.eh3d` reader.

### Text that two JSON libraries may read differently

A member name repeated in one object, or an escape that is half of a surrogate pair, is never written by a conforming writer (canonical JSON, 1.3), but libraries differ in what they read from it (chapter 8). Do not build a decision on such a record.

### Content

Nothing here says that a design, a machine program or a simulation is right. A program from a project is checked against the limits of the person before it reaches a machine.

## 4.6 What signatures cover since version 1.1

Both members are optional and are covered by the signature that holds them, because unknown members are signed (4.1). A 1.0 reader ignores them.

* **A branch signature names the project.** A writer of 1.1 that signs a branch first sets the member `project_id` of `branch.json` to the `id` of the project. A signed branch whose `project_id` differs from that of the project is invalid (`021`). Without the member the branch is judged as in 1.0.
* **A project signature covers the branch records.** A writer of 1.1 that signs a project first sets `record_hash` in each item of `branches`: the SHA-256 of the bytes of its `branch.json`. A project signature whose index has a `record_hash` that does not match is invalid (`021`). Without the signature the member is not judged, and a writer that changes a `branch.json` removes or updates it.

A receiver that needs these protections checks that the members are there.

## 4.7 Extensions under the project signature (version 1.2)

`project.json` MAY have `extensions`: a list with `{id, content_hash}` for each `x-<name>` folder of the file, `id` the name of the folder and `content_hash` the hash of all its files (chapter 2.5, `extension.json` included).

* A writer of 1.2 that signs a project sets it first, as an empty list when there is no extension.
* When the project has a signature that is not invalid, and the member is there and is not such a list, or does not name every extension of the file with its current hash and nothing else, the finding is the **warning** `029`. A folder changed or added after signing is then noticed.
* `029` does not make the signature invalid. A writer of 1.1 keeps a member it does not know: when it leaves an extension out and signs again, as the export of 10.1 does, its signature is right and the list is old. The extensions of a file with `029`, or whose project signature does not have the member, are **not signed**, and a program that needs them signed MUST NOT use them.
* Without a signature the list is not judged. A writer that changes, adds or removes an extension updates the list or removes the member, and drops the project signature.

`audit/` stays outside: it grows after signing. A 1.1 reader keeps the member as unknown and does not judge it.
