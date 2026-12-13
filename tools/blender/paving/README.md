# Signature road and paving surfaces (#2663)

## Source

All tiles are generated offline with Google Nano Banana (see [How to access Nano Banana](../../../docs/worlds/nano-banana-handoff.md#how-to-access-nano-banana)), checked in as untouched raw `.jpg` sources, and packed into seamless compressed WebP tiles by `tools/blender/pack-textures.mjs`. No runtime image generation occurs.

| World | Raw source | Dimensions | SHA-256 | Packed WebP | Bytes |
| --- | --- | --- | --- | --- | ---: |
| Indianapolis Brickyard | `../caribana/pilot-sources/asphalt-tile-raw.jpg` | 1024 × 1024 | (pilot sheet, see Caribana art guide) | `courses/brickyard-asphalt.webp` | 61,042 |
| Old Town Criterium | `sources/oldtown-setts-raw.jpg` | 1024 × 1024 | `87f91263f1276bbe63ecf2dcf0dac56e1abf7e58350bec16b44632247c11053d` | `courses/oldtown-setts.webp` | 36,376 |
| Arenberg Forest | `sources/arenberg-pave-raw.jpg` | 1024 × 1024 | `a1ad66b9ba92792092c48cf940485e55132a0555ff6c56edf13d300af94f4364` | `courses/arenberg-pave.webp` | 38,790 |
| Amsterdam Canals | `sources/amsterdam-clinker-raw.jpg` | 1024 × 1024 | `6ba25703c1d054319d1d65be1ed9cc6692be3a1dd067aa92ffebb1e2044a984e` | `courses/amsterdam-clinker.webp` | 28,576 |
| Brooklyn Bridge Commute | `sources/brooklyn-timber-raw.jpg` | 1024 × 1024 | `15b395082e3db80f4adc5f3b484b661a134c662bc90e45ee0a3103708ff6037c` | `courses/brooklyn-timber.webp` | 26,236 |
| Copacabana | `sources/copacabana-paving-raw.jpg` | 1024 × 1024 | `6007c6c8f53f8d56471e2819f05b2de746009ab769fba860d2d46b11dce7f60e` | `courses/copacabana-paving.webp` | 39,898 |

## Offline rebuild & deterministic check

```sh
for m in brickyard oldtown arenberg amsterdam brooklyn copacabana; do
  node tools/blender/pack-textures.mjs tools/blender/paving/$m.json --check
done
```
