# Arenberg Forest from the saddle

Choose Arenberg Forest in Map Select and start a solo race. GCN’s *Don’t Get Dropped* has 22 stages over 25:00. The 10.725 km course climbs 34 m. The 2.4 km straight pavé runs from 0.32 to 2.72 km. The captures use a simulated bike at 90 rpm and the 1024 × 768 race HUD on Low/WebGL 2.

| View | Original | Revised | Reference details |
| --- | --- | --- | --- |
| Wallers approach, 0.03 km | [Before](before-mine.jpg) | [After](after-mine.jpg) | The colliery’s winding wheels sit on a sloped steel lattice above the brick works. Real 10 and 11. |
| Five-star entrance, 0.29 km | [Before](before-gate.jpg) | [After](after-gate.jpg) | The name and star symbols identify the sector. Spectators line metal barriers and flags mark the front of the crowd. Real 01, 05, 08 and 09 and games 01 and 05. |
| Railway bridge, 0.42 km | [Before](before-bridge.jpg) | [After](after-bridge.jpg) | The narrow bridge spans the straight, standing on piers outside the racing line. Stone crowns rise above the muddy shoulders. Real 02–04 and game 03. |
| Forest pavé, 1.25 km | [Before](before-pave.jpg) | [After](after-pave.jpg) | Rough granite blocks, a broken canopy and successive tree trunks mark the vanishing point. The commissaire moto leads a car with spare wheels. Grit lifts from its rear tyre. Real 05–07 and 12–15 and games 02, 04 and 05. |
| Sector exit, 2.71 km | [Before](before-exit.jpg) | [After](after-exit.jpg) | The rutted pavé ends where the forest road returns to tarmac. The route continues through woodland for the remaining class stages. Real 04, 12–15 and game 04. |

The headframes and bridge stay fixed like Caribana’s skyline. One original stone atlas covers the crowned road at a physical scale of 3.2 m per tile. Near trees add cutout oak and birch leaf sprays over the larger crown shapes. A bounded convoy uses ride time, moves aside as it is passed and holds on pause. Reduced motion disables the small camera displacement and tyre plume. [Original references and credits](../../worlds/arenberg/SOURCES.md)

## Simulated tablet

Headed Chromium 159.0.8154.6 ran on an Apple M5 Pro at 1024 × 768, DPR 1 and 4× CPU throttle, using Low/WebGL 2. After nine seconds of warm-up, the bike covered 0.83 km in each one-minute measurement. Frames were counted when the world submitted a draw. The entrance sample included a 241.9 ms frame.

| Section | Submitted FPS | Display FPS | p95 interval | Longest interval | Peak draw calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sector entrance | 119.42 | 119.10 | 10.3 ms | 241.9 ms | 28 |
| Forest pavé | 120.54 | 120.00 | 9.6 ms | 13.6 ms | 23 |

Reproduce from the frontend workspace with `npm run perf -- arenberg-tablet --headed`.

## Rider and camera review (#2464)

The Roubaix previews show riders close together. The credited sector photographs give a clearer view of the straight vanishing point. The new framing keeps a strip of pavé beneath the wheel and separates the rider from the vehicle at the left edge. Both lines of trunks still lead into the distance.

Compare the [course brief](../../worlds/arenberg/README.md), [credited photographs and game views](../../worlds/arenberg/SOURCES.md) and three preview frames from [location footage](https://www.youtube.com/watch?v=9vW4_xQqDfI). The previews provide context only. The game references informed the space around the bike.

| Race moment | Original camera | Revised camera |
| --- | --- | --- |
| Starting grid | [Before](2464-before-opening.jpg) | [After](2464-after-opening.jpg) |
| Busy section near 1,250 m | [Before](2464-before-busy.jpg) | [After](2464-after-busy.jpg) |
| First work interval | [Before](2464-before-effort.jpg) | [After](2464-after-effort.jpg) |

[Camera settings, shared cyclist checks and control tests](../race-effort.md) apply to these views.
