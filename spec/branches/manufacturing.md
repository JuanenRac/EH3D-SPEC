# Branch `manufacturing`, format 1.0

The manufacturing job that other programs make results from.

A reader of the job needs `manufacturing/project.json` with a member `layers`: a list of `{path, kind?, name?}`. `path` is under `layers/` and MUST name a file of the branch; `kind` is one of `copper`, `solder_mask`, `silkscreen`, `paste`, `outline`, `drill`, `other` (default `other`); `name` defaults to the file name. At most 256 layers and 256 MiB of layer bytes. Schema: `schemas/manufacturing-job.schema.json`.

Two shapes of `project.json` exist and a reader MUST accept both:

1. **Package shape.** The entries of a `.eh3dproj` 1.0.0 package (`project.json`, `layers/`, `toolpaths/`, `vision/`), without its `integrity.json`, byte for byte: `format_version`, `id`, `name`, `created`, `modified`, `units` (`millimetres` or `inches`), `zero_piece`, `layers`, `tools`, `toolpaths`, `fiducials`, `notes`.
2. **Launcher shape.** `{"name", "layers", "zero": {"x","y"}}`, written indented by SUITE-LAUNCHER, with the program record `manufacturing.json`. Layer entries MAY hold more members; they are kept.

A writer of the launcher shape MUST NOT rewrite a job of the package shape into it. A tool that exports a `.eh3dproj` MUST only do so from the package shape.
