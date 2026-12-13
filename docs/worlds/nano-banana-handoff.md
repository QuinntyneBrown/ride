# Nano Banana handoff

Implementation paused at commit `0786f35d7`. **Resume with [#2668](https://github.com/QuinntyneBrown/ride/issues/2668).** The priority is original Nano Banana artwork. No new images were generated with Nano Banana or a substitute during this work. All texture changes below reuse existing source material.

## Shared rider (#2668, incomplete)

Commit `e6abb418a` integrated three lazy WebPs with the shared cyclist. The [current packer](../../tools/blender/rider-detail.mjs) derives bib grain from the Caribana jersey fabric and masks helmet vents and tyre ribs over carbon grain. The [matched close-ups and measurements](../screenshots/rider-surfaces/2668.md) cover this intermediate version. The three maps total 13,546 bytes. The isolated cyclist used 12 draws before and after, the initial bundle stayed at 89.19 kB gzipped and sampled hand and ankle errors stayed below 0.001 mm. The later [jersey and carbon work](../screenshots/rider-surfaces/2661.md) shows the combined result.

1. Restore Nano Banana access. Gemini CLI had a personal login, no image extension and no available image API key. For the [CLI extension](https://github.com/gemini-cli-extensions/nanobanana), configure its key locally outside the repository. Do not substitute another generator.
2. Use the [rider reference](caribana/concepts/rider-bike-reference.jpg) and [art guide](caribana/art-guide.md) to generate dedicated matte lycra, subtle aero helmet and tyre sidewall sources. Save the originals and record the exact model, prompts and checksums using the [provenance template](../../tools/blender/texture-provenance.md).
3. Update the rider packer to consume those sources. Keep the existing filenames, palettes, rig, animation and contact points. Rebuild with `node tools/blender/rider-detail.mjs`. Limit each output to 15 kB and all three together to under 50 kB.
4. Repeat the matched Low/WebGL2 captures, lazy loading and race-exit disposal checks, draw and bundle comparison and contact measurements against the new art. Confirm the new result before moving to the remaining issues.

## Other changes already on this branch

| Issue | Work and remaining scope |
| --- | --- |
| #2667 | Shared chase preview capture and cadence checks. Selected courses have new previews and offline tests. The full catalogue capture pass remains unverified. |
| #2666 | The [course asset audit](course-assets.md) covered 195 GLBs. Both embedded images were WebP. No embedded PNG or JPEG needed conversion. |
| #2665 | [Central Park](../../tools/blender/foliage/README.md) reuses pilot trees. Dedicated regional art remains for blossom, evergreen, Mediterranean and coastal foliage. |
| #2664 | [Notting Hill](../screenshots/notting-hill-carnival/2664.md) combines pilot masqueraders and spectators with existing London artwork. The other seven festival worlds still need dedicated sheets. |
| #2663 | [Brickyard](../screenshots/indianapolis-brickyard/2663.md) uses pilot asphalt. Old Town, Arenberg, Amsterdam, Brooklyn Bridge and Copacabana still need their surface work. |
| #2662 | Added the [offline WebP and GLB packer](../../tools/blender/pack-textures.md), manifests and regeneration checks. |
| #2661 | Shared the existing Caribana jersey and carbon maps across course riders. |

The branch also contains camera, road contact, scenery, lighting, rendering and preview changes for [Yosemite](../screenshots/yosemite-valley/2646.md), [Winterlude](../screenshots/winterlude-ottawa/2645.md), [Winnats](../screenshots/winnats-pass/2644.md), [Wicklow](../screenshots/wicklow-gap/2643.md), [Westminster](../screenshots/westminster-rush-hour/2642.md), [Vienna](../screenshots/vienna-ringstrasse/2641.md) and [Victoria Harbour](../screenshots/victoria-harbour/2640.md). These are separate from generating new artwork. Vice City (#2639) was inspected only. Its earlier preview refresh belongs to #2667. No causeway or camera implementation was started for #2639.

## Verification at the stopping point

The full `node tools/verify/verify.mjs` run passed in 624.1 seconds, including frontend builds, budgets, formatting, lint, unit tests, backend checks and Chromium behaviour specs. The branch also limits local macOS Chromium concurrency and uses Metal for live scene tests. The new course comparisons report sampled draw counts. Sustained 60 FPS, frame timing on the simulated tablet and independent rider feedback remain unverified for the revised courses. No issues should close automatically from this handoff.
