# Maple Avenue from the saddle

Each pair shows the production course renderer on High at 1600 × 900. The camera follows the same cyclist at 30 seconds of ride time. The first column records [the branch before the update](https://github.com/QuinntyneBrown/ride/commit/f50fb89777e5601cf2129adde83572d803ed0eca). [Field references](../README.md) describe the street details behind each view.

| Location | Earlier | Revised |
| --- | --- | --- |
| Maples, 0.12 km | ![Earlier maples](before-120.jpg) | ![Revised maples](after-120.jpg) |
| Porches, 1.19 km | ![Earlier porches](before-1190.jpg) | ![Revised porches](after-1190.jpg) |
| Sprinkler, 2.46 km | ![Earlier sprinkler](before-2460.jpg) | ![Revised sprinkler](after-2460.jpg) |
| Paper, 3.73 km | ![Earlier paper](before-3730.jpg) | ![Revised paper](after-3730.jpg) |
| Neighbours, 4.91 km | ![Earlier neighbours](before-4910.jpg) | ![Revised neighbours](after-4910.jpg) |
| Loop, 6.35 km | ![Earlier loop](before-6350.jpg) | ![Revised loop](after-6350.jpg) |

## Capture notes

I sampled the chase camera every 25 cm for the full 6,575 m in each detail setting, with reduced motion both on and off. The rider’s point on the pavement stayed between 65.7% and 69.1% of the frame height. I also inspected four frames per moving scene between 29.5 and 30.8 seconds. Watch the outer streams separate into droplets, the band turn with the paper and the leash dip as the dog trots.

| Distance | High draw calls | Low draw calls | High triangles | Low triangles |
| --- | ---: | ---: | ---: | ---: |
| 120 m | 81 | 49 | 217,176 | 110,438 |
| 1,190 m | 72 | 50 | 219,279 | 119,185 |
| 2,460 m | 87 | 56 | 231,992 | 212,890 |
| 3,730 m | 90 | 71 | 211,296 | 201,492 |
| 4,910 m | 84 | 52 | 209,604 | 121,412 |
| 6,350 m | 69 | 51 | 117,813 | 110,813 |

These counts come from WebGL2 with one rider, no HUD and a crank angle of 1.2 radians. The Low viewport was 768 × 576 with a 576 × 432 drawing buffer. The catalogue uses the Low view at 120 m for the thumbnail and 6,350 m for the wider clearing. The [tablet benchmark](../../../../frontend/e2e/perf/suburbia-tablet.perf.ts) measures sustained frame rate separately on the test device.
