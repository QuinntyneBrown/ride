# Sixth Street, Austin from the saddle

Choose Sixth Street, Austin in Map Select. The 39 original GCN Training stages of *Get Pumped With Grace* run for 33:40 on ten laps of a flat 1.545 km circuit. Each lap passes the same festival stages, Brazos Street corner and East Sixth murals. The six matched comparisons keep the simulated bike at 90 rpm and the HUD visible.

| Viewpoint | Original | Revised | References and details |
| --- | --- | --- | --- |
| Driskill approach, 0.08 km | [Before](before-brazos.jpg) | [After](after-brazos.jpg) | Stone arches, balconies, cornices and packed sidewalks. Real 01, 03, 07, 10 and 11, games 01 and 03. |
| Ritz block, 0.37 km | [Before](before-ritz.jpg) | [After](after-ritz.jpg) | Vertical red sign, illuminated entrances and SXSW street banner. Real 02 and 08, game 02. |
| Open stage, 0.64 km | [Before](before-festival.jpg) | [After](after-festival.jpg) | Guitar, singer, drums and revellers behind crowd-control barriers. Real 01, 02 and 14, game 04. |
| East Sixth, 1.12 km | [Before](before-east.jpg) | [After](after-east.jpg) | Painted walls and lit entrances appear past the festival vehicles. Real 09, 12, 13 and 15, game 05. |
| Downtown turn, 2.08 km | [Before](before-skyline.jpg) | [After](after-skyline.jpg) | The older commercial streets meet the distant contemporary towers. Real 03, 04 and 11, games 01 and 04. |
| Final lap, 15.38 km | [Before](before-finish.jpg) | [After](after-finish.jpg) | Crosswalks, street lamps, star wires and cross-street light trails frame the return toward Brazos. Real 04–06 and 10, game 03. |

The old commercial fronts and hotel balconies stand under a fixed downtown skyline. Recessed club doors, lit letters and individual bulbs colour the pavement. Shared instance geometry draws guitarists, drummers, vocalists and festival crowds from ride time. Pausing holds the strumming hand. The Texas stars, street lamps, shutters, crosswalks, food trucks and pedicabs share baked batches. [Credited references](../../worlds/austin/SOURCES.md)

## Simulated tablet

Headed Chromium 159.0.8154.6 on Apple M5 Pro, 1024 × 768 at DPR 1, Low/WebGL 2, 4× CPU throttle and fake bike pedalling. Each one-minute moving sample followed nine seconds of warm-up. The submitted rate counts actual draws. The offset in the second sample places the bike at the busiest section.

| Section | Scene offset | HUD distance | Submitted FPS | Display FPS | p95 interval | Longest interval | Peak calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Brazos and the Ritz | 0 m | 0.12 km to 0.95 km | 120.31 | 120.00 | 9.7 ms | 18.9 ms | 109 |
| Live stages and crowds | 594 m | 0.12 km to 0.95 km | 120.10 | 119.98 | 9.7 ms | 18.5 ms | 109 |

Reproduce from the frontend workspace with `npm run perf -- austin-tablet --headed`.

## Rider and camera review (#2469)

The night walk shows bright lettering against dark façades and crowds near the kerb. At the grid the crossing stripes now provide a reference for the rear tyre. At the stage the new distance separates the two riders from the barriers without placing the neon behind the target text.

Compare the [course brief](../../worlds/austin/README.md), [credited photographs and game views](../../worlds/austin/SOURCES.md) and three preview frames from [location footage](https://www.youtube.com/watch?v=eTnBupYgSN8). The footage previews provide context for the stills. The cycling game references informed the clearance around the bike.

| Race moment | Original camera | Revised camera |
| --- | --- | --- |
| Starting grid | [Before](2469-before-opening.jpg) | [After](2469-after-opening.jpg) |
| Busy section near 640 m | [Before](2469-before-busy.jpg) | [After](2469-after-busy.jpg) |
| First work interval | [Before](2469-before-effort.jpg) | [After](2469-after-effort.jpg) |

[Camera settings, shared cyclist checks and control tests](../race-effort.md) apply to these views.

## Moving shadow on Sixth Street

The earlier camera review predates the night shadow correction. Compare the [fixed wheel outlines](night-shadow-before.png) with the [moving rider projection](night-shadow-after.png) near 630 m. Both frames use Low/WebGL 2 at 1024 × 768 with the same 90 rpm input and resistance 18. Their road positions differ by 22 cm.

In 14 frames sampled 160 ms apart, the original silhouette held the same pose throughout the pedal stroke. The revised rider casts the shape of the wheels, crank, shoes and body. The projection updated 43 times between the first and last samples. Raising the directional light reduced the level-road reach from 3.40 m in the first moving version to 1.50 m. The paint remains visible under the rear tyre. Blackpool uses the same light model. Docklands retains shadows from its street lamps.
