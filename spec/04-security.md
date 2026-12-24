# 4. Security

Integrity is always on (chapter 2). Everything below is optional and off unless a person or a setting asks for it.

## 4.1 Signatures

The algorithm of this version is Ed25519 (RFC 8032) with strict verification (weak public keys are rejected).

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

A record with an integer that no double holds exactly has no canonical form: it cannot be signed and a signature on it is invalid.

A reader that judges signatures MUST apply:

* A branch signature covers the branch only if `branch` equals the folder and `content_hash` equals the computed branch hash; otherwise it is invalid.
* A project signature is valid only if the index matches the file: it states every non-extension branch with its current hash and nothing else.
* Status is one of unsigned, valid, invalid, unknown key, unchecked (no key available, or integrity not verified). Invalid is finding `021`. When a signature is required, unsigned, unknown key and unchecked are finding `022`.
* A signature whose `algorithm` the reader does not have cannot be judged: its status is unknown key, also when the reader has a key of that `key_id`, and never invalid for that reason. The `value` of an `ed25519` signature that is not 128 lower-case hexadecimal digits is invalid.
* A wrong signature does not stop the opening; the program decides.

A writer MUST NOT replace a signature of another key, or one that does not verify, without an explicit agreement (`026`). A writer MUST NOT sign a sealed project or a branch whose hash does not match.

**Keys** are kept outside every project. No key is ever stored in a file, and a program MUST NOT attach a secret key to a project (`015`). The key files of the suite are text: a header line (`eh3d-ed25519-public-v1` or `eh3d-ed25519-secret-v1`) and one line of 64 hexadecimal digits; a secret key under a password uses the header `eh3d-ed25519-locked-v1`. The key file formats are informative in this version.

A signature says who signed, not that the content is right. A requirement for a branch that is not in the file is not satisfied by its absence: a program that requires a signed branch MUST first check that the branch is there.

## 4.2 Encryption of a branch

`branch.json` stays in clear and names the method:

```json
{"algorithm":"xchacha20-poly1305","key_id":"mykey","parameters":{"kdf":"argon2id-v19","m":65536,"t":3,"p":1,"salt":"<32 hex>"}}
```

* The key is Argon2id version 1.3 of the password with the salt (16 random bytes), memory `m` KiB, `t` passes, `p` lanes. A writer uses 64 MiB, 3 passes, 1 lane by default. A reader MUST refuse, before deriving anything, a cost above 1 GiB of memory, 16 passes, 16 lanes or 4 GiB of memory times passes (`015`).
* Every file of the branch except `branch.json` is stored as `01`, a random 24 byte nonce, the ciphertext and a 16 byte tag (41 bytes more than the clear file), with XChaCha20-Poly1305.
* The associated data is `eh3d-branch-encryption-v1`, a zero byte, `xchacha20-poly1305`, a zero byte, the branch identifier, a zero byte, the name of the file inside the branch.
* A clear file is at most 256 MiB. `key_id` is at most 64 characters of letters, digits and `-_.:`. A new password has at least 12 characters.
* The hashes of `integrity.json` and of the branch cover the stored (encrypted) bytes.
* Reading an encrypted branch without the key is refused (`023`); a wrong password and a damaged file give the same answer. An unknown algorithm or derivation is `015`.
* A writer MUST NOT save a clear branch over an encrypted one (`023`). Decrypting is a separate, deliberate action.

Names, sizes, the number of files and the record of the branch are not hidden. This construction has had no independent review.

## 4.3 Seal

A seal `{by, at, reason?}` on the project or on a branch means read-only: a writer refuses it (`020`). It is a rule between programs; signing the record as well makes it provable.

## 4.4 What a reader must do with a hostile file

A reader MUST treat every byte as untrusted: apply the limits of chapter 5 while decompressing, never build a path on disk from a name without the checks of chapter 1, never write over an existing file when extracting, never run, open or download anything that the file names.
