# 7. Registry

## 7.1 Branch names

| Branch | Format | Written by | Chapter |
| --- | --- | --- | --- |
| `pcb` | 1.0 | PHOENIX-PCB | `branches/pcb.md` |
| `cad` | 1.0 | PHOENIX-CAD | `branches/cad.md` |
| `3dp` | 1.0 | PHOENIX-3DP | `branches/3dp.md` |
| `laser` | 1.0 | PHOENIX-LASER | `branches/laser.md` |
| `cnc` | 1.0 | PHOENIX-CNC | `branches/cnc.md` |
| `pnp` | 1.0 | PHOENIX-PNP | `branches/pnp.md` |
| `manufacturing` | 1.0 | SUITE-LAUNCHER, packaging tools | `branches/manufacturing.md` |
| `drillpro`, `routepro`, `isocam`, `stencilcam`, `gerberviewer` | 1.0 | the program of the same name | `branches/manufacturing-results.md` |
| `autolevel` | 1.0 | AUTOLEVEL | `branches/autolevel.md` |
| `camdebug` | 1.0 | CAM-DEBUGGER | `branches/camdebug.md` |
| `common` | 1.0 | shared | `branches/shared.md` |
| `docs/<name>` | 1.0 | the program `<name>`; `docs/project` is shared | `branches/shared.md` |
| `attachments` | 1.0 | shared | `branches/shared.md` |
| `code` | 1.0 | STUDIO, SUITE-LAUNCHER (section Fabrication) | `branches/code.md` |
| `firmware` | 1.0 | STUDIO, SUITE-LAUNCHER | `branches/firmware.md` |
| `assembly` | 1.0 | STUDIO, SUITE-LAUNCHER | `branches/assembly.md` |
| `test` | 1.0 | STUDIO, SUITE-LAUNCHER | `branches/test.md` |
| `production` | 1.0 | whoever manufactures; imported by the owner | `branches/production.md` |
| `product` | 1.0 | STUDIO, SUITE-LAUNCHER | `branches/product.md` |
| `vision` | reserved | nothing writes it yet | `branches/vision.md` |
| `x-<name>` | free | anybody | `branches/shared.md`, chapter 3.6 |

`audit` and `docs` alone are not branches.

The text files inside the branches are specified in [`formats/`](formats/).

## 7.2 Artifact names used in `depends`

| Artifact | Version | Meaning |
| --- | --- | --- |
| `outline2d` | 1, 2 | Outline of a board or a 2D drawing; 2 has cutouts or keep-outs (`branches/pcb.md`) |
| `mesh3d` | 1 | A 3D model |
| `toolpath` | 1 | A machine program |
| `placements` | 1 | Table of part positions |
| `bom` | 1 | Bill of materials |
| `feeders` | 1 | Table of feeders |
| `job-layers` | 1 | Layers of the `manufacturing` job |
| `file` | 1 | Any other file |

A reader MUST accept an artifact name it does not know.

## 7.3 Version numbers

See chapter 6. The words of `marked` in `common/release.json` are `code`, `cad` and `origin`. Diagnostic codes 001 to 030 are assigned (chapter 5); the next free code is 031.

The tables of 5.2, 7.1, 7.2 and 7.4 are also in `registry/registry.json`, for programs (chapter 11.4).

## 7.4 Signature labels and identifiers

`eh3d-branch-signature-v1`, `eh3d-project-signature-v1`, `eh3d-branch-encryption-v1`, and since 1.1 `eh3d-lot-signature-v1`. Algorithms: `sha256` (integrity), `ed25519` (signature), `xchacha20-poly1305` with `argon2id-v19` (encryption).
