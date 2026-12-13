# Offline course textures

Install the locked frontend dependencies and Playwright Chromium. From the repository root, check a rebuild in memory before replacing any files.

```sh
node tools/blender/pack-textures.mjs tools/blender/caribana/textures.json --check
node tools/blender/pack-textures.mjs tools/blender/foliage/centralpark.json --check
```

Omit `--check` to write the output. The old `caribana/pack_pilot.mjs` and `foliage/pack.mjs` commands use the same manifests. The CLI reads files locally and runs its canvas operations in an offline Chromium context. Use the same browser revision when comparing encoded bytes.

## Manifest

Use [Caribana](caribana/textures.json) for an embedded atlas, road and standalone textures, or [Central Park](foliage/centralpark.json) for a standalone tree atlas.

- `sources` maps each source name to a JPEG, PNG or WebP path relative to the manifest. Record the source in the [provenance template](texture-provenance.md).
- `textures` maps each recipe name to a `kind`, WebP `quality` from 0 to 1, and an optional `file` relative to `frontend/projects/ride/public/`. A texture without a file can feed a model directly.
- A `tile` takes a `source`, an even square pixel `size`, a `crop` fraction in (0, 1] and optionally a target luminance `mean` from 0 to 1. A half-tile offset and crossfade join the edges.
- A `road` tiles the same input across `width` × `height`. The width must be divisible by `size` and the height by `repeatHeight`. The `bake` source supplies lane markings and shadow placement. `blur` is the radius in pixels used to soften the shadow contribution.
- An `atlas` has `width`, `height` and ordered `layers`. Each layer names a `source`, a `key`, transparent `padding` and destination `cells` in [left, top, width, height] pixels from the upper left. Each subject scales uniformly and aligns to the bottom of its cell. Supply explicit source column `boundaries` of length cell count plus one when subject widths vary. Otherwise the packer detects clear columns and falls back to equal divisions.
- Use `alpha` to retain transparency from an existing cutout. Use `border` to flood only the white background touching the edges. Use `border-and-gaps` for the pilot costumes and flag spectators with enclosed pure-white gaps. Use `interior-sky` for pale sky inside branches. Use `white-matte` for dark foliage on white sheets where partly transparent edges need white removed from their RGB channels.
- Optional `model.file` points to an existing public GLB. Map unique embedded image names to recipe names in `model.images`. The packer replaces those buffer views, aligns the BIN chunk and updates texture references to `EXT_texture_webp`. Unselected images retain their original encoding. Use a single embedded buffer without meshopt byte offsets.

## Caribana validation (#2662)

The two rider WebPs and the full GLB matched the checked-in bytes in offline Chromium. Replacing both images in the old 8,887,824-byte GLB from `c0e3807a5` produced the same 4,185,340-byte model. Replacing only the road kept the PNG parade atlas. Three.js 0.187.0 GLTFLoader decoded both maps (2048 × 2048 and 864 × 2400) in Chromium. The isolated full-model view submitted 62 draws and 66,952 triangles on each of WebGL 2 and WebGPU, with the active backend checked before rendering.
