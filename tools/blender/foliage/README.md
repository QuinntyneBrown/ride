# Regional foliage cutout atlases (#2665)

All raw sheets are generated offline with Google Nano Banana (see [How to access Nano Banana](../../docs/worlds/nano-banana-handoff.md#how-to-access-nano-banana)), checked in as untouched `.jpg` sources, and packed into compressed WebP cutout atlases with transparent gutters via `tools/blender/pack-textures.mjs`. No runtime image generation occurs.

| Region / worlds | Raw source | Dimensions | SHA-256 | Manifest & output WebP | Bytes |
| --- | --- | --- | --- | --- | ---: |
| Central Park deciduous | `../caribana/pilot-sources/trees-sheet-raw.jpg` | 1344 × 756 | (pilot sheet, see Caribana art guide) | `centralpark.json` → `courses/centralpark-canopy.webp` | 149,916 |
| Kyoto sakura | `sources/sakura-trees-raw.jpg` | 1344 × 756 | `30ac1e3fd19f2d359617220b512796a709a939b943e1d67c300e405786cc8c66` | `kyoto.json` → `courses/kyoto-sakura.webp` | 267,104 |
| Cherry Blossom shore | `sources/sakura-trees-raw.jpg` + `cherryblossom-visitors.webp` | 1344 × 756 | `30ac1e3fd19f2d359617220b512796a709a939b943e1d67c300e405786cc8c66` | `cherryblossom.json` → `courses/cherryblossom-shore.webp` | 414,730 |
| Stanley Park evergreens | `sources/evergreen-trees-raw.jpg` | 1344 × 756 | `1014aba280f9713bea25158d3d06c1c76808a6f7e72059aa2858854706189d5c` | `stanleypark.json` → `courses/stanleypark-cedars.webp` | 232,042 |
| South Beach palms | `sources/coastal-palms-raw.jpg` | 1344 × 756 | `c38f1bfb243fe87fdd34279350d44a976f1363c614026db3c90d258b4cd10cb0` | `southbeach.json` → `courses/southbeach-royals.webp` | 210,476 |
| Copacabana promenade | `sources/coastal-palms-raw.jpg` + `copacabana-beachgoers.webp` | 1344 × 756 | `c38f1bfb243fe87fdd34279350d44a976f1363c614026db3c90d258b4cd10cb0` | `copacabana.json` → `courses/copacabana-promenade.webp` | 220,226 |
| Cinque Terre & Algarve (Mediterranean) | `sources/mediterranean-trees-raw.jpg` | 1344 × 756 | `5d4d260a31d5ef25949ef01db6dd02b9fc4730e8ab07348a4ddc4cbea276ee88` | `regional.json` → `courses/mediterranean-trees.webp` | 55,106 |
| Ibiza, South Beach & Copacabana (Coastal palms) | `sources/coastal-palms-raw.jpg` | 1344 × 756 | `c38f1bfb243fe87fdd34279350d44a976f1363c614026db3c90d258b4cd10cb0` | `regional.json` → `courses/coastal-palms.webp` | 135,814 |

## Offline rebuild & deterministic check

```sh
for m in centralpark kyoto cherryblossom stanleypark southbeach copacabana regional; do
  node tools/blender/pack-textures.mjs tools/blender/foliage/$m.json --check
done
```
