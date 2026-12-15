# Brush Ferry

![Brush Ferry paintbrush icon](assets/brush-ferry.svg)

Offline brush conversion for artists moving between Clip Studio Paint, Procreate, Photoshop, Krita and Infinite Painter.

## Download and run on Windows or Linux

[Get the standalone HTML from GitHub](https://github.com/Oanderso/Brush-Ferry/blob/main/BrushFerry.html) — click the **Download raw file** button near the top of the file view. Alternatively, [open the raw HTML](https://raw.githubusercontent.com/Oanderso/Brush-Ferry/main/BrushFerry.html) and save it to disk as `BrushFerry.html`.

GitHub Releases, when published, are available [here](https://github.com/Oanderso/Brush-Ferry/releases). Each release contains the HTML and its SHA-256 checksum. Starting with v1.3.1, releases also include the standalone SVG paintbrush icon and a multi-resolution Windows ICO icon.

The app header and browser tab favicon use the same embedded paintbrush artwork. The HTML remains offline and self-contained. For a Windows desktop shortcut, use Properties → Change Icon and select the downloaded `brush-ferry.ico`. On Linux, use the SVG as the icon for your desktop launcher. The file manager may continue to show its normal HTML file icon.

### Getting started

1. Download and save `BrushFerry.html`.
2. Double-click the saved file in Windows File Explorer or your Linux file manager, or open it using your browser's Open File dialog (Ctrl+O). Chrome or Edge/Chromium are recommended. No installation, server or internet connection is needed after download.
3. Choose or drag in your brush files. Preview the results, optionally rename or deselect individual brushes, set the output format and collection name, then click Save.
4. Import the resulting file into your drawing app.

All processing takes place locally in the browser. The app does not upload brush files or contact external services.

## Supported input and output

| Input | Krita bundle | Infinite Painter individual | Infinite Painter set |
| --- | --- | --- | --- |
| Clip Studio Paint .sut | .bundle | .prbr | .przp |
| Procreate .brush | .bundle | .prbr | .przp |
| Procreate .brushset | .bundle | .prbr | .przp |
| Photoshop .abr | .bundle | .prbr | .przp |
| ZIP containing supported brushes | .bundle | .prbr | .przp |

Mixed input formats can be converted in one batch. Photoshop reader accepts ABR versions 1, 2, 6, 7, 9 and 10, subject to the supported record layouts. Unknown or damaged records may be skipped; check the conversion log.

## Importing the converted brushes

**Krita:** Open Settings → Manage Resources → Import Resources and select the .bundle. Find the presets in Brush Presets. Restart or refresh the brush list if needed. Use the brush editor (F5) for adjustments.

**Infinite Painter:** Open Import → Files and choose a .przp set or .prbr brush. Import .przp files intact. If you selected individual brushes and exported more than one, extract the resulting ordinary ZIP first and import the individual .prbr files.

### Infinite Painter reference brushes

Public native brush examples are available at [rebooting/infinite_painter_brushes](https://github.com/rebooting/infinite_painter_brushes/tree/master/brushes), including [Solid Pen (.prbr)](https://raw.githubusercontent.com/rebooting/infinite_painter_brushes/master/brushes/Solid%20Pen%20%2820230514095535%29.prbr). This is a reference collection maintained by someone else; observe its applicable rights. Brush Ferry does not redistribute those example brushes.

The Infinite Painter format implementation also draws on [ABR-to-PRZP-Brush-converter](https://github.com/Iurika-N-T-R/ABR-to-PRZP-Brush-converter). See the [official Infinite Painter import documentation](https://docs.infinitestudio.art/painter/data/assets/) and [brush creation documentation](https://docs.infinitestudio.art/painter/brushes/creating/).

## Fidelity and known limitations

- Brush engines have different rendering and dynamics. Tips, supported textures, size, spacing, pressure, flow, rotation and scatter are translated where possible. Results are approximations.
- Built-in Procreate shapes and grains may be replaced by generated equivalents. Missing assets cannot be reproduced exactly.
- Infinite Painter export is experimental. The archive structure, image files, hashes and ZIP index were tested; importing and drawing in Infinite Painter on a physical tablet still needs verification.
- Advanced mixing, smudging, dual tips, color/tilt dynamics and proprietary effects may be simplified or lost. Infinite Painter export uses a primary tip.
- Previews are simulated. Test on a blank canvas and keep your original files.
- Maximum tip size affects raster resources and memory usage. Use a lower setting for very large batches on mobile.

## Development

The self-contained HTML file is the canonical distributable. See [architecture and maintenance](docs/ARCHITECTURE.md) for the embedded modules, output contracts, regression checklist and safe edit procedure.

Third-party notices are included inside the app. The conversion engine is adapted from [sandyseacastle/brush-converters](https://github.com/sandyseacastle/brush-converters) (MIT). JSZip, sql.js and blakejs retain their notices. Infinite Painter settings templates are adapted from the CC0 project linked above.
