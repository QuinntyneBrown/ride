# Festival and parade cutout atlases (#2664)

All raw sheets are generated offline with Google Nano Banana (see [How to access Nano Banana](../../docs/worlds/nano-banana-handoff.md#how-to-access-nano-banana)), checked in as untouched `.jpg` sources, and packed into compressed WebP cutout atlases with clean alpha defringing via `tools/blender/pack-textures.mjs`. No runtime image generation occurs.

| World | Raw source | Dimensions | SHA-256 | Manifest & output WebP | Bytes |
| --- | --- | --- | --- | --- | ---: |
| Notting Hill Carnival | `../caribana/pilot-sources/` + `london-onlookers.webp` | 1344 × 756 | (pilot sheets) | `nottinghill.json` → `courses/nottinghill-mas.webp`, `courses/nottinghill-crowd.webp` | 146,384 / 130,302 |
| Sambadrome Carnival, Rio | `sources/sambadrome-alas-raw.jpg` | 1344 × 756 | `334d71e2eafda225e0cc5b0664960387413101c003434e90c9312e6f5938b3cc` | `sambadrome.json` → `courses/sambadrome-alas.webp` | 163,720 |
| Mardi Gras, New Orleans | `sources/mardigras-band-raw.jpg` | 1344 × 756 | `d8921858fa2818f628a91164bdbd0c03da92993f39f0195e72d8abce26d0cd3a` | `mardigras.json` → `courses/mardigras-band.webp` | 88,266 |
| Trinidad J'Ouvert | `sources/jouvert-aprons-raw.jpg` | 1344 × 756 | `1b0e0334d8f90d12ac3da40f39ce4aefb2c5b5e7dc8ad39296854904a387dfd6` | `jouvert.json` → `courses/jouvert-aprons.webp` | 66,534 |
| Junkanoo, Nassau | `sources/junkanoo-costumes-raw.jpg` | 1344 × 756 | `f32a18b1f71ab3d98a45071c838e3f9df2d795295a4c922ef97c620ca5ec062c` | `junkanoo.json` → `courses/junkanoo-costumes.webp` | 181,270 |
| Diwali, Jaipur | `sources/diwali-families-raw.jpg` | 1344 × 756 | `553e20f7c3c369a6b60ffa51e3cac187302114e224b5747d4129a2b9cb24e1ee` | `diwali.json` → `courses/diwali-families.webp` | 70,994 |
| Brighton Pride | `sources/brighton-pride-raw.jpg` | 1344 × 756 | `1be54bad2bfa74ec57b29e4c60a639b7baeaea8652d4dbc1530ae499cfa16b72` | `brighton.json` → `courses/brighton-pride.webp` | 94,176 |
| St. Patrick's Parade | `sources/stpatricks-parade-raw.jpg` | 1344 × 756 | `44ea582a1f31d887e459098ce3a7fcdaa407c8d4755b7c22e1499030415046af` | `stpatricks.json` → `courses/stpatricks-parade.webp` | 73,322 |

## Offline rebuild & deterministic check

```sh
for m in nottinghill sambadrome mardigras jouvert junkanoo diwali brighton stpatricks; do
  node tools/blender/pack-textures.mjs tools/blender/festival/$m.json --check
done
```
