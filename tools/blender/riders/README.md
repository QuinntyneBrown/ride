# Shared rider surfaces (#2668)

## Source

- **Course landmark and viewing distance:** Shared road cyclist (`CourseCyclistKit` in `frontend/projects/world/src/course-cyclist.ts`), visible continuously at 2–4 m chase distance across all courses.
- **Reference:** [Rider & bicycle turnaround reference](../../../docs/worlds/caribana/concepts/rider-bike-reference.jpg) and [Caribana Parade Nano Banana art guide](../../../docs/worlds/caribana/art-guide.md). Original artwork; no third-party photographs bundled.
- **Generator:** Google Nano Banana via Antigravity’s built-in `image-generator` subagent (`generate_image`). See [How to access Nano Banana](../../../docs/worlds/nano-banana-handoff.md#how-to-access-nano-banana).

| Raw source (relative to `tools/blender/riders/`) | Dimensions | SHA-256 | Prompt summary |
| --- | --- | --- | --- |
| `sources/bib-lycra-raw.jpg` | 1024 × 1024 | `160b014ad880463cd6b0119ababdac142343de23821dc693d971105422c9875a` | Seamless 1:1 flat top-down orthographic macro of neutral mid-grey (~50% luminance) matte technical cycling bib-short compression lycra with dense fine vertical warp-knit interlock grain, shadowless studio lighting, zero folds, seams, vignette, logos or text. |
| `sources/helmet-vent-raw.jpg` | 1024 × 1024 | `22536e93cf0648f5a594a2edfc8c4699975ec04f173819fc6bafc7fe3a04ee47` | 1:1 flat orthographic top-down UV-style surface map of a neutral-white satin-lacquered polycarbonate aero road cycling helmet crown with five symmetric sculpted dark-charcoal longitudinal cooling vents, subtle beveled rim highlights, and clean bright-white outer margins for rim/strap UV sampling; no head, straps, logos or text. |
| `sources/tyre-sidewall-raw.jpg` | 1344 × 756 | `921b11c9e3c4d7be90fae51046db519407f74a734e7c19d64fbbd10c69f7eb9a` | Seamless flat orthographic horizontal macro strip of an unwrapped 700c road racing tyre in neutral monochrome grey: matte vulcanized center slick grain, mirrored diagonal herringbone shoulder file-tread micro-ribs, woven-casing sidewall texture and horizontal moulding bead lines; shadowless, zero logos or text. |

## Processing

- **Packer:** `tools/blender/rider-detail.mjs` (offline Chromium canvas; no network calls during packing or riding).
- **`bib-lycra.webp`:** Central 85% crop of `sources/bib-lycra-raw.jpg`, 192 × 192 tile, 2D half-tile cosine crossfade for seamless wrapping, luminance normalized to neutral mid-grey (`128`) for `overlay` compositing in `kitTexture`, WebP quality `0.68` → `frontend/projects/ride/public/riders/bib-lycra.webp` (**4,174 B**).
- **`helmet-vent.webp`:** `sources/helmet-vent-raw.jpg` inset by 10 px on a 256 × 256 white canvas, neutral monochrome luminance curve (crisp charcoal vents, bright white lacquer shell) with an 8 px clean white border fade for rim/strap/cradle UVs, WebP quality `0.72` → `frontend/projects/ride/public/riders/helmet-vent.webp` (**2,628 B**).
- **`tyre-sidewall.webp`:** `sources/tyre-sidewall-raw.jpg` resized to 256 × 64, 1D horizontal half-tile cosine crossfade for `RepeatWrapping` around the wheel torus, neutral monochrome mapped into `145..250` so ribs read cleanly over dark `TYRE` (`0x101114`) vertex colour, 4 × 4 white top-left fallback corner, WebP quality `0.72` → `frontend/projects/ride/public/riders/tyre-sidewall.webp` (**1,288 B**).
- **Combined size:** **8,090 B** (budget: <= 15,000 B each, < 50,000 B combined).
- **Rebuild command:**

```sh
node tools/blender/rider-detail.mjs
```

## Evidence

See [docs/screenshots/rider-surfaces/2668.md](../../../docs/screenshots/rider-surfaces/2668.md) and [docs/screenshots/rider-surfaces/2661.md](../../../docs/screenshots/rider-surfaces/2661.md) for matched Chromium WebGL 2 Low-detail (0.6) close-ups at `(1.55, 1.68, 2.65)` → `(0, 0.82, 0)`, 28° FOV, 900 × 1100 viewport, rider 4 at 1.2 rad. Draw calls remained 12 (5,021 triangles), all 4 mapped textures emitted disposal events on teardown, initial bundle delta remained 0.00 kB, and `rider.glb` / `tools/blender/rider.py` geometry and contact points were unchanged.
