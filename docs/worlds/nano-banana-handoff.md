# Nano Banana handoff

Implementation paused at commit `0786f35d7` and resumed on [#2668](https://github.com/QuinntyneBrown/ride/issues/2668) once Nano Banana access was documented and restored.

## How to access Nano Banana

Never substitute another image generator when Nano Banana artwork is required, and never call an image-generation service at runtime from the app. All Nano Banana images are generated offline, checked in as raw sources, documented with [the provenance template](../../tools/blender/texture-provenance.md), and packed into compressed WebP/GLB assets before shipping.

### 1. Inside Antigravity (recommended — no external API key required)

In Antigravity (`agy` CLI or Antigravity IDE), Google Nano Banana is built in through the `image-generator` subagent:

1. Delegate image generation to `invoke_subagent` with `TypeName: "image-generator"` and a self-contained brief specifying aspect ratio, orthographic/lighting constraints, palette neutrality, and reference file paths (for example `docs/worlds/caribana/concepts/rider-bike-reference.jpg`).
2. The `image-generator` subagent calls `generate_image` (powered by Nano Banana) and writes a `.jpg` into the conversation's artifact directory (`~/.gemini/antigravity-cli/brain/<conversation-id>/`), returning the saved path.
3. Copy the untouched `.jpg` into the appropriate `tools/blender/<area>/sources/` folder, record its dimensions, SHA-256 checksum (`shasum -a 256`), and exact prompt in that folder's provenance `README.md`, and pack it offline into `frontend/projects/ride/public/`.

### 2. From Gemini CLI (standalone fallback)

When running outside Antigravity with Gemini CLI:

1. Install the [Gemini CLI Nano Banana extension](https://github.com/gemini-cli-extensions/nanobanana).
2. Set `GEMINI_API_KEY` (or the extension's configured image API key) in your local shell environment outside the repository — never commit keys or `.env` files.
3. Save the generated originals under `tools/blender/<area>/sources/`, record provenance (model, prompt, dimensions, SHA-256), and run the offline packer.

## Shared rider (#2668, complete)

Dedicated Nano Banana sources for matte bib-short lycra (`bib-lycra-raw.jpg`), sculpted five-vent aero helmet shell (`helmet-vent-raw.jpg`), and 700c road tyre sidewall/shoulder tread (`tyre-sidewall-raw.jpg`) are checked in under `tools/blender/riders/sources/` with full provenance in [tools/blender/riders/README.md](../../tools/blender/riders/README.md).

- `node tools/blender/rider-detail.mjs` packs the three dedicated sources into `frontend/projects/ride/public/riders/bib-lycra.webp` (4,174 B), `helmet-vent.webp` (2,628 B), and `tyre-sidewall.webp` (1,288 B) — **8,090 B combined** (well under the 15 kB each / 50 kB combined limits).
- [Matched Low/WebGL 2 close-ups and measurements](../screenshots/rider-surfaces/2668.md) confirm 12 draws and 5,021 triangles before batching, 4/4 texture disposal on teardown, 0.00 kB initial bundle delta, and unchanged `rider.glb` / `tools/blender/rider.py` contact geometry (< 0.001 mm error). The combined [jersey and carbon review](../screenshots/rider-surfaces/2661.md) has also been refreshed on top of the new Nano Banana sources.

## Other changes already on this branch

| Issue | Work and remaining scope |
| --- | --- |
| #2667 | Complete. Shared chase preview capture (`frontend/e2e/perf/chase-preview.ts`) and automated Playwright preview/legibility/offline suite (`frontend/e2e/race-world-previews.spec.ts`). |
| #2666 | Complete. The [course asset audit](course-assets.md) covered 195 GLBs. Both embedded images were WebP. No embedded PNG or JPEG needed conversion. |
| #2665 | Complete. [Regional foliage atlases](../../tools/blender/foliage/README.md) for Central Park, Cherry Blossom, Kyoto, Stanley Park, South Beach, Copacabana, Cinque Terre/Algarve (Mediterranean), and Ibiza/coastal palms. |
| #2664 | Complete. [Festival cutout atlases](../../tools/blender/festival/README.md) for Notting Hill, Sambadrome, Mardi Gras, J'Ouvert, Junkanoo, Diwali, Brighton Pride and St. Patrick's Parade. |
| #2663 | Complete. [Brickyard](../screenshots/indianapolis-brickyard/2663.md) plus dedicated Nano Banana seamless WebP tiles for Old Town, Arenberg, Amsterdam, Brooklyn Bridge and Copacabana ([provenance](../../tools/blender/paving/README.md)). |
| #2662 | Added the [offline WebP and GLB packer](../../tools/blender/pack-textures.md), manifests and regeneration checks. |
| #2661 | Shared the existing Caribana jersey and carbon maps across course riders. |

The branch also contains camera, road contact, scenery, lighting, rendering and preview changes for [Yosemite](../screenshots/yosemite-valley/2646.md), [Winterlude](../screenshots/winterlude-ottawa/2645.md), [Winnats](../screenshots/winnats-pass/2644.md), [Wicklow](../screenshots/wicklow-gap/2643.md), [Westminster](../screenshots/westminster-rush-hour/2642.md), [Vienna](../screenshots/vienna-ringstrasse/2641.md) and [Victoria Harbour](../screenshots/victoria-harbour/2640.md). These are separate from generating new artwork. Vice City (#2639) was inspected only. Its earlier preview refresh belongs to #2667. No causeway or camera implementation was started for #2639.

## Verification at the stopping point

The full `node tools/verify/verify.mjs` run passed in 624.1 seconds, including frontend builds, budgets, formatting, lint, unit tests, backend checks and Chromium behaviour specs. The branch also limits local macOS Chromium concurrency and uses Metal for live scene tests. The new course comparisons report sampled draw counts. Sustained 60 FPS, frame timing on the simulated tablet and independent rider feedback remain unverified for the revised courses. No issues should close automatically from this handoff.
