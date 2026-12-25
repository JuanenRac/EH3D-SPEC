# Rules shared by the branches of manufacture, format 1.0

Added in version 1.1. These apply to `code`, `firmware`, `assembly`, `test`, `production` and `product`.

A reader of version 1.0 does not know these branches: it keeps every byte of them, verifies them with `integrity.json` and counts them in the content hash and in the project signature.

## What is not repeated here

The board and its test points are in `pcb`, the fabrication data in `manufacturing`, the placements and the electronic bill of materials in `pnp`, the enclosure in `cad`, the machine programs in `3dp`, `cnc` and `laser`, documents in `docs/<name>` and data sheets in `attachments`. A branch of manufacture names what is there (a reference designator, a file of `docs/`) and holds no second copy of it.

## Who writes

| Branch | Written by | `app` |
| --- | --- | --- |
| `code`, `firmware`, `assembly`, `test`, `product` | The section "Fabrication" of EH3D-STUDIO and EH3D-SUITE-LAUNCHER | the branch identifier |
| `production` | The program of whoever manufactures; the owner's program imports it | the branch identifier |

The permission rules of chapter 2.8 apply: a program writes these branches only when it is a writer of them.

## The record

`code`, `firmware`, `assembly`, `test` and `product` each have one record named after the branch (`firmware/firmware.json`); `production` has one record per lot (`production.md`).

* It has `"schema": 1`. A greater value is the finding `015` for the branch.
* It is JSON, written indented and ending with a line feed; canonical form is not required.
* It is at most 16 MiB (chapter 5).
* A reader MUST ignore members it does not know, and a writer MUST keep them.
* Words of a list that may grow (an interface, a kind of step) are open: a reader MUST accept a word it does not know, and a program MUST NOT act on a step or a target whose word it does not know.
* A record that is present MUST be valid, or the finding is `015` for the branch. The record of an encrypted branch is not checked. A branch without its record is not an error; a program then finds nothing in it.
* A value that names a file is a name relative to the branch folder, and the file MUST be in the branch.

An identifier of these records (`id`) is 1 to 64 characters of letters, digits and `._-`, starting with a letter or a digit. It is unique within its list.

## Sizes

An entry of these branches is at most 256 MiB: a reader of version 1.0 applies that limit to them and **refuses the whole file** above it. Version 1.1 defines no links to outside data and no splitting of files in these branches. Data that does not fit stays outside the project (see chapter 8). A writer SHOULD tell the person when the file passes 500 MiB, and MUST NOT put into these branches build outputs that are not used, dependency folders or development kits.

## Secrets

A project is passed on. A program MUST NOT put into any of these branches a secret key, a password, a token or a credential:

* a writer MUST refuse a file whose name ends in `.pem`, `.key`, `.p12`, `.pfx`, `.jks` or `.keystore` when it holds private key material, and any file that holds the text `PRIVATE KEY-----`, `eh3d-ed25519-secret-v1` or `eh3d-ed25519-locked-v1`;
* a firmware image that is to be signed by the device is put in already signed; the project holds the public key or its identifier;
* credentials of a unit are made where the unit is made. The project says **what** to provision, never the value.

A check of names and text cannot find every secret; the person who exports is responsible for what leaves.

## Encryption

Each of these branches MAY be encrypted on its own (chapter 4.2). Names, sizes and `branch.json` stay in clear.
