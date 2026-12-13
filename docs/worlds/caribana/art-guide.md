# Caribana Parade · Nano Banana Pilot Art Guide

This art guide establishes the stylized-realistic visual direction for the [Issue #2651](https://github.com/QuinntyneBrown/ride/issues/2651) Google Nano Banana pilot on **Caribana Parade** (Toronto’s Lake Shore Boulevard). Every shipped asset is pre-baked and compressed offline; a ride never calls an image generation service and finishes cleanly when connectivity drops.

## 1. Visual direction & invariants

1. **Preserve the chase camera & course layout.** The camera stays centered behind the rider with the rear tyre clear of the route profile panel, Lake Shore Boulevard’s 24 m repeating asphalt strip and paired white lane dashes framing the racing line, and the CN Tower fixed on the distant skyline.
2. **Cohesive stylized-realism.** Warm August afternoon light (`#fff4de` sun, clear blue sky, subtle skyline haze), crisp warm-ink silhouettes on Low/WebGL 2, readable at 40–50 km/h on a 1024 × 768 tablet without noisy high-frequency clutter.
3. **Rider identity & mechanics intact.** Every rider keeps their assigned jersey colour (`--jersey-*`), race number, skin/hair/bike palette (`rider-look.ts`), baked IK hand-to-hood and foot-to-pedal contact (`rider.glb`, ADR 0036), and cadence-driven pedalling. Fabric weave and carbon-frame textures modulate the existing materials rather than baking a single colour.
4. **Legible live telemetry.** Current cadence, target cadence and target resistance remain high-contrast in Angular and SVG over both bright sunlit asphalt and dark tree shadows in light and dark themes.

## 2. Matched before-and-after concept

| Baseline chase view | Target Nano Banana concept | What changes |
| --- | --- | --- |
| ![Baseline chase view](concepts/chase-concept-before.jpg) | ![Target chase concept](concepts/chase-concept-after.jpg) | Crisp sun-baked asphalt aggregate with clean dappled tree shadows (no radial projection spikes); sharper feathered masqueraders and flag-waving roadside crowds; breathable jersey micro-mesh and satin-carbon bike materials; CN Tower, barricades, stilt walkers, wheeled King and racing line preserved. |

## 3. Rider & bicycle reference views

![Rider and bicycle turnaround reference](concepts/rider-bike-reference.jpg)

- **Jersey fabric:** Fine micro-mesh knit weave (`riders/jersey-weave.webp`, 256 × 256 seamless neutral luminance map) multiplied onto the dynamic `kitTexture` canvas so every rider’s colour, trim design, `"TELO"` wordmark and race number stay intact while gaining believable cloth grain and pocket depth.
- **Bicycle equipment:** Fine satin-matte 3K carbon twill (`riders/bike-carbon.webp`, 256 × 256 seamless tile) and tuned matte-satin PBR response on the merged static frame/wheel mesh without adding draw calls or changing tube geometry (`course-cyclist.ts`, `tools/blender/rider.py`).

## 4. Source references, prompts & reproducible processing

All real-world and game references are credited in [SOURCES.md](SOURCES.md) (`real-01`–`real-15`, `game-01`–`game-05`) and remain outside the shipped app. Raw Nano Banana source sheets are checked in under `tools/blender/caribana/pilot-sources/` and turned into compressed shipping assets by `tools/blender/caribana/pack_pilot.mjs`.

| Asset | Source / reference | Google Nano Banana prompt summary | Raw file | Processing & shipping output |
| --- | --- | --- | --- | --- |
| Chase-camera after concept | `frontend/projects/ride/public/maps/caribana-parade-photo.jpg`, `SOURCES.md` real 01, 05, 08, 12 | Image-to-image restyle preserving exact chase camera, cyclist #4, CN Tower, barricades, masqueraders and racing line in sun-drenched stylized-realistic cycling-game art; no HUD or text overlays. | `docs/worlds/caribana/concepts/chase-concept-after.jpg` | Reference only (not shipped in app). |
| Rider & bike turnaround | `tools/blender/rider.py`, `course-cyclist.ts` | Studio-lit rear three-quarter chase view and right-side profile of Telo Ride cyclist (#4, terracotta `#E85D3B` micro-mesh jersey, charcoal yoke, black bib shorts, aero helmet) on a 56 cm satin-carbon 700c road bike. | `docs/worlds/caribana/concepts/rider-bike-reference.jpg` | Reference only (not shipped in app). |
| Jersey micro-mesh knit | Rider turnaround reference | Seamless 1:1 flat orthographic macro of ~80% light-gray technical cycling jersey micro-mesh knit fabric, even shadowless lighting, vertical rib & micro-perforations. | `tools/blender/caribana/pilot-sources/jersey-fabric-raw.jpg` | Cropped to seamless periodic region, normalized to neutral mean luminance, resized to 256 × 256 WebP → `frontend/projects/ride/public/riders/jersey-weave.webp`. |
| Carbon fibre weave | Rider turnaround reference | Seamless 1:1 flat orthographic macro of satin-matte 3K diagonal twill woven carbon fibre (`#1E2126`–`#2F333B`), even diffuse lighting. | `tools/blender/caribana/pilot-sources/carbon-weave-raw.jpg` | Periodic blend, resized to 256 × 256 WebP → `frontend/projects/ride/public/riders/bike-carbon.webp`. |
| Lake Shore asphalt tile | `SOURCES.md` real 01, 08, 12; `road.jpg` | Seamless 1:1 flat top-down orthographic sun-baked charcoal-grey tarmac (`#5A5E64`) with fine mineral aggregate and delicate hairline cracks, no shadows or road paint. | `tools/blender/caribana/pilot-sources/asphalt-tile-raw.jpg` | Tiled across all 3 strips of the 864 × 2400 road atlas, blended with spike-filtered baked tree shadows and crisp double-yellow / white road edge lines from the original bake, encoded as WebP/JPEG inside `caribana-tablet.glb`. |
| Masquerader cutouts (4) | `SOURCES.md` real 01–07; `split_mas.py` UV row `0.49 < v < 0.81` | 16:9 sprite sheet of 4 full-body Caribana masqueraders (crimson/gold, royal blue/aqua, coral-orange/gold, emerald/lime-gold feathered backpieces) on pure `#FFFFFF` with zero shadows. | `tools/blender/caribana/pilot-sources/masqueraders-sheet-raw.jpg` | Background-keyed to clean alpha with edge defringing, auto-bounded per figure, packed into the exact 4 `Mas_*` UV cells of the 2048 × 2048 `parade-atlas`. |
| Roadside crowd & island flags | `SOURCES.md` real 08–11, 15; `Art_*` crowd UV cell | 16:9 cutout strip of 13 diverse Caribana spectators standing on one baseline waving Trinidad & Tobago, Jamaica, Guyana and Barbados flags on pure `#FFFFFF` with zero shadows. | `tools/blender/caribana/pilot-sources/crowd-strip-raw.jpg` | Background-keyed to clean alpha, packed into the exact `Art_*` crowd UV cell (`u: 0.002..0.563, v: 0.814..0.998`). |
| Lakefront park trees (2) | `SOURCES.md` real 12–14; `Art_*` tree UV cells | 16:9 sheet of 2 sunlit August Toronto park trees (broad sugar maple left, upright green ash/elm right) on pure `#FFFFFF` with zero shadows. | `tools/blender/caribana/pilot-sources/trees-sheet-raw.jpg` | Background-keyed to clean alpha, packed into the exact 2 `Art_*` tree UV cells (`u: 0.002..0.490` and `u: 0.502..0.865`). |

## 5. Rebuilding the assets offline

```sh
node tools/blender/pack-textures.mjs tools/blender/caribana/textures.json
blender -b -t 1 --factory-startup -P tools/blender/caribana/boulevard.py
```

The [shared packer](../../../tools/blender/pack-textures.md) reads `tools/blender/caribana/pilot-sources/*` and the existing `caribana-tablet.glb` mesh/UV/shadow layout, composites the compressed textures (using `EXT_texture_webp` for the alpha atlas and optimized road map), and writes the updated `caribana-tablet.glb` plus `frontend/projects/ride/public/riders/jersey-weave.webp` and `bike-carbon.webp`.

## 6. Accessing Nano Banana

See [How to access Nano Banana](../nano-banana-handoff.md#how-to-access-nano-banana) for generating new offline source sheets using Antigravity's built-in `image-generator` subagent (no external API key required) or the Gemini CLI Nano Banana extension.
