# Branch `firmware`, format 1.0

The binaries of the product and how to put them into its chips. The shared rules are in [`fabrication-common.md`](fabrication-common.md).

| File | Content |
| --- | --- |
| `firmware.json` | The record. |
| `images/<target>/<name>` | The images of a target. |
| `inventory.cdx.json` | Inventory of the third party components and their licences (chapter 10.4). |

## firmware.json

Schema: `schemas/firmware.schema.json`.

| Member | Rule |
| --- | --- |
| `schema` | 1 |
| `targets` | list, at most 1000 |
| `targets[].id` | identifier |
| `targets[].component` | `chip` (the expected part, not empty), `reference?` (designator of `pcb`), `part_number?` |
| `targets[].interface` | `swd`, `jtag`, `uart`, `usb-dfu`, `usb-serial`, `isp`; open word |
| `targets[].images` | list of images |
| `targets[].steps` | list of steps, in the order in which they are done |

### Images

| Member | Rule |
| --- | --- |
| `id` | identifier, unique in the target |
| `file` | a file under `images/` |
| `kind` | `bin`, `hex`, `uf2`, `elf`; open word |
| `address` | integer from 0; required when `kind` is `bin` |
| `version` | not empty |
| `size`, `sha256` | of the file; they MUST agree with it (`015`) |
| `reproducible` | optional, true when the same source and tools give the same bytes |
| `source` | optional `{branch_hash?, revision?, toolchain?}`: what the image was built from |
| `signed_with` | optional, identifier of the **public** key the device verifies the image with |

`source.branch_hash` is the branch hash of `code` when the image was built (chapter 2.5). It is data and **not** a reference in `depends`: it stays true and stays there when `code` is not in the file. A writer MUST NOT add a `depends` of `firmware` on `code`.

An `elf` image holds source paths and symbols. They MUST be removed when the image is exported (chapter 10.4).

### Steps

Each step has a `kind` and the members of that kind.

| `kind` | Members |
| --- | --- |
| `erase` | `region?` `{address, size}` |
| `write` | `image` |
| `verify` | `image` |
| `fuse` | `name`, `value` (text), `irreversible` (boolean) |
| `provision` | `name` of what is provisioned; never a value |
| `reset` | |

`image` names an image of the same target (`015`).

## Safety

A program that programs a chip:

* MUST NOT program, run or send anything because it opened the file;
* MUST verify integrity and, when the file came for manufacture, the project signature (chapter 10) before writing;
* MUST read the identity of the chip and compare it with `component.chip`, and stop when it differs;
* **MUST ask a person to confirm each irreversible operation on each unit**, also in an automatic line. One confirmation never covers a second unit, a lot or a second operation. A `fuse` step without `irreversible`, or with a value other than `false`, is irreversible. No setting, signature or earlier answer replaces the confirmation;
* MUST NOT do a target that holds a step of a `kind` it does not know.
