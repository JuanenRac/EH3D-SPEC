# Branches `drillpro`, `routepro`, `isocam`, `stencilcam`, `gerberviewer`, format 1.0

Each program reads the job of `manufacturing` and keeps its results in its own branch. The five branches have the same layout.

```
<branch>/<branch>.json                       "schema": 1, "source": "manufacturing"
<branch>/taken/manufacturing/layers/...      copies of the layers the results were made from
<branch>/result/<name>                       the results
```

`depends` holds one reference to `manufacturing` with artifact `job-layers`, version 1, whose `uses` are the copies. When the job changes the reference is out of date (`019`), and the next save MUST drop the results that were made from the older job.

| Branch | Layer kind | Result name | Content |
| --- | --- | --- | --- |
| `drillpro` | `drill` | `drill-<layer>.txt` | plan as text |
| `routepro` | `outline` | `route-<layer>.txt` | plan as text |
| `isocam` | `copper` | `iso-<layer>.<ext>` | machine program |
| `stencilcam` | `paste` | `stencil-<layer>.<ext>` | stencil file |
| `gerberviewer` | any | `layers.svg` | picture |

`<layer>` is the file name of the layer without extension. When two layers would give the same name, the prefix is followed by `+` and the whole path of the layer under `layers/`, with `/` written as `+`.

The result files are described in [`../formats/cam-results.md`](../formats/cam-results.md). Nothing in a result is run.
