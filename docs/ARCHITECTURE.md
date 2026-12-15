# Architecture and maintenance

This guide describes the v1.3 implementation and is intended for humans and coding agents maintaining the converter.

## Project layout

| Path | Responsibility |
| --- | --- |
| `BrushFerry.html` | Canonical source and downloadable offline application |
| `README.md` | Installation, formats, reference brushes and limitations |
| `tools/modules.py` | Inspect, extract and rebuild the embedded JS modules |
| `docs/ARCHITECTURE.md` | Architecture, contracts and regression checklist |

The single HTML file includes all dependencies and resources. The browser needs no package manager, internet connection or local HTTP server. GitHub's file preview does not run HTML; download the file and open it locally.

## Conversion pipeline

```mermaid
flowchart TD
 A[File selection or drop] --> B[Detect extension and inspect ZIP]
 B --> C[CSP SQLite reader]
 B --> D[Procreate archive reader]
 B --> E[Photoshop ABR reader]
 C --> F[Shared mapped presets and resources]
 D --> F
 E --> F
 F --> G[Simulated previews and selection]
 G --> H[Krita bundle writer]
 G --> I[Infinite Painter writer]
 I --> J[PRBR individual]
 I --> K[PRZP set]
```

### Embedded modules

The HTML contains an embedded JavaScript object named `modules` with 32 named modules. The `moduleUrl(path)` helper recursively converts relative module imports into cached blob URLs. Keep imports in the existing relative ES-module form and avoid cycles. A restrictive content-security policy prevents remote network requests.

| Area | Embedded module paths |
| --- | --- |
| CSP read | lib/csp/sut.js, lib/csp/c2f.js, lib/csp/effector.js, lib/convert/inputs.js |
| CSP conversion | lib/convert/csp-to-krita.js, lib/krita/mapping.js |
| Procreate read | lib/bplist.js, lib/procreate/read.js, lib/procreate/settings.js, lib/procreate/builtins.js |
| Procreate conversion | lib/convert/procreate-to-krita.js, lib/krita/from-procreate.js |
| Photoshop read | lib/photoshop/abr.js, brush.js, descriptor.js, pattern.js, stream.js (all under lib/photoshop/) |
| Photoshop conversion | lib/convert/photoshop-to-krita.js, lib/krita/from-photoshop.js |
| Shared mapping and packing | lib/convert/to-krita.js, lib/convert/common.js, lib/krita/preset.js, lib/krita/kpp.js, lib/krita/bundle.js, lib/krita/gih.js |
| Image and byte helpers | lib/pixels.js, lib/image.js, lib/format.js, lib/png.js, lib/bytes.js, lib/inflate.js, lib/tar.js |

JSZip and sql.js are embedded scripts. The SQL WebAssembly binary is held in the base64 `binary` string. BLAKE2b hashing is provided by embedded blakejs, used for Infinite Painter image references. Preserve these dependencies and the notices in the HTML credits section.

### UI and routing

The final inline script owns the UI. Important functions:

- `run(list)` groups source files by detected format, including entries in mixed ZIPs. It runs each source route with a shared `ResourcePool`, accumulates failures, and creates the preview list.
- `moduleUrl(path)` resolves embedded modules. Do not replace this with network fetches.
- `lock(v)` disables controls during conversion or export and updates the Save button.
- `updateOutput()` switches import help and the Save button label without rereading inputs.
- `painterImage()`, `painterBrush()`, `packPainter()` encode Infinite Painter resources, metadata and containers.
- `save.onclick` selects the proper writer from `formatBox.value` and downloads the resulting Blob.

The `ready` object holds mapped presets, resources, rendered thumbnails and failure count. `choices` has aligned entries containing included state and optional renamed name. Keep the ordering invariant between presets, thumbnail items, KPP entries and choices. Test renaming, duplicate names and deselection whenever changing either writer.

### Shared mapped brush contract

Each conversion route reads its input and maps presets through `mapPresets` in lib/convert/to-krita.js. The pool deduplicates shared brush tips and textures across all source groups.

A preset contains its name, Krita parameter dictionary, preview/dab representation, mapped-feature labels, warnings and optional tags. The dab representation includes:

- `mask` — width, height and byte coverage, where 255 represents paint.
- `size` in pixels, `spacing` as a fraction of tip width, `angle` in degrees.
- `ratio`, opacity and flow, follow-stroke and random rotation flags, scatter.
- Optional pressure curves as arrays of [input, output] points in the 0–1 range.
- Optional texture pattern, scale, depth and jitter approximations.

Infinite Painter currently exports from this intermediate representation, so changes to a source mapper can affect both targets. Keep the underlying pixel polarity consistent and explicitly track unsupported target features. Do not assume an intermediate Krita feature appears in the Infinite Painter output.

## Output contracts

### Krita

The common writer generates individual KPP PNG files containing embedded preset XML, tip and pattern resources, a preview, metadata and manifest packaged as a .bundle archive. Keep required resource references, unique names and manifest contents consistent. Filter unused resources when packing a subset.

### Infinite Painter

A .prbr is a ZIP container with `properties.json`, the `preview` image, and when applicable `head` and `texture` images. The exporter uses a settings template derived from public format research, then maps size, opacity, flow, spacing, rotation, pressure profiles, scatter and grain where possible. Headers are PNG image bytes stored under extensionless entry names. The current implementation names custom image references using the BLAKE2b-512 digest of the exact image bytes.

The .przp set contains an `index.json` with folder and brush entries and nested `Brushes/<name>.prbr` files. Index brush names must match entry basenames. Multiple individual brush exports are delivered in an ordinary ZIP for extraction.

Relevant references:

- [Public Infinite Painter brush samples](https://github.com/rebooting/infinite_painter_brushes/tree/master/brushes)
- [ABR-to-PRZP exporter](https://github.com/Iurika-N-T-R/ABR-to-PRZP-Brush-converter)
- [Infinite Painter asset import documentation](https://docs.infinitestudio.art/painter/data/assets/)

These are reverse-engineered format mappings, and exact behavior can vary by Infinite Painter version. The size conversion factor and some dynamics mappings are empirical. The target exporter uses the primary tip and simplified textures. Do not describe it as fully validated without a device test.

## Safe editing workflow

1. Download or clone the repository. Run the current HTML in a browser to establish a baseline.
2. Use Python 3.10 or newer to extract readable ES modules, modify only the relevant modules, and rebuild a new candidate:

   ```sh
   python tools/modules.py check
   python tools/modules.py extract work
   # Edit work/lib/... as needed.
   python tools/modules.py rebuild work BrushFerry-candidate.html
   python tools/modules.py --html BrushFerry-candidate.html check
   ```

   The helper uses only the Python standard library. It preserves the surrounding HTML, WASM and inline scripts and refuses to overwrite the output file. Extraction creates a new directory. Commit the tested canonical HTML after review. Do not commit the temporary extracted files unless intentionally migrating the project to a modular source layout.

3. For UI changes or Infinite Painter writer changes, edit the inline code following `const urls={};`; the extraction helper handles only the embedded module object. Leave the embedded vendor code intact unless upgrading a dependency intentionally.
4. Test all routes and outputs before replacing the canonical HTML. Update both the visible version and README with any compatibility change.
5. Keep all third-party license notices and source references intact.

## Regression checklist

- Open a local copy in an offline browser. There should be no missing modules, network requests, or console errors.
- Load one .sut, .brush, .brushset and .abr independently. Include sampled and round tips and a textured brush.
- Test mixed ZIPs, invalid file types, damaged records, duplicate names, and large brush packs.
- Change output type after loading; rename and deselect presets. Export all three targets. Verify selected counts and names.
- Inspect Krita bundle manifests and resource references, then import into Krita and paint a pressure-sensitive stroke.
- Open generated .prbr and .przp archives. Parse their JSON and test ZIP integrity; check the hash of each referenced image and match all index entries to stored brushes.
- Test the native brush file and generated outputs on a physical Infinite Painter device. Confirm the brush appears with its intended tip and size, opacity, pressure and texture. Record app version and discrepancies.
- Repeat at the available maximum tip sizes, and on Android and desktop browsers when possible.

### Verification history

v1.1 added Procreate input and mixed CSP/Procreate batches. v1.2 added Infinite Painter exports, checked in a browser using synthetic fixtures with archive and hash validation. v1.3 added the Photoshop reader. Six ABR files (including real public test fixtures and a generated legacy fixture) yielded 46 presets and successfully exported all three formats in browser tests. A mixed test ZIP retained six valid brushes and skipped three malformed inputs. These tests established file generation, not visual equivalence or physical-device compatibility. The public sample collection is linked for reference and is not bundled.

## Privacy and scope

The app runs entirely in the browser and does not upload assets. Preserve the offline behavior. Large input archives may use significant browser memory. Users should convert only brushes they have permission to use, and keep the originals.
