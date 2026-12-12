# Shipping course assets (#2666)

Run `npm run assets:size` from `frontend/`. The production build job and local verifier run the same inventory. The script reads each GLB's JSON chunk and reports embedded PNG and JPEG candidates. It warns at 2,000,000 bytes per embedded PNG and checks that embedded WebP images have an `EXT_texture_webp` reference. The threshold applies to encoded bytes. A PNG is compressed even when larger than this threshold.

## First audit

The checkout at `a41b665d1` contained 195 GLBs totalling 404,234,284 bytes under `frontend/projects/ride/public/`. The only embedded images were the Caribana parade atlas and road. Both already used WebP. There were no PNG or JPEG candidates to convert, so this audit saved zero additional bytes. The [Caribana pilot](../screenshots/caribana-parade/2651.md) accounts for the earlier reduction.

| Public folder | Bytes including models |
| --- | ---: |
| courses | 604,233,818 |
| maps | 44,999,260 |
| riders | 483,812 |
| worlds | 5,419,994 |
| Total | 655,136,884 |

This counts every file in the four folders once. A single ride loads a subset. The model total overlaps the folder totals.

To inspect a separate export, pass a directory with `npm run assets:size -- /path/to/export`. Running this against the pre-pilot Caribana model from `c0e3807a5` reported the 5,052,503-byte parade PNG and 663,898-byte road JPEG and emitted one large PNG warning. No shipping files are rewritten by the inventory.
