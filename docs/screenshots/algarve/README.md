# Algarve Cliffs

The original GCN *Get Fit in 40* plan has 22 stages. The 16.8 km race climbs 113 m on the clifftop road. These paired captures follow the simulated rider at 90 rpm in the production solo race with the HUD visible, using the 1024 × 768 Low/WebGL 2 profile.

| Rider view | Previous world | Coastal course | References |
| --- | --- | --- | --- |
| Starting straight | [Before](before-opening.jpg) | [After](after-opening.jpg) | Real 05–07 and 14 show stepped white façades above the coves. Real 09–11 and game 01–02 inform the sightline past the pines. |
| Headland approach, 0.21 km | [Before](before-arch.jpg) | [After](after-arch.jpg) | Real 01–03, 08, 12 and 13 show sandstone beds, shadowed arch mouths and the beach below. Game 03–04 show the space to leave to either side of the cyclist. |
| Cove bend, 0.53 km | [Before](before-cove.jpg) | [After](after-cove.jpg) | Real 04 and 15 inform the sea cave and the lighthouse beyond it. Game 05 informs how the landmark reads against the horizon. |

Caribana keeps buildings readable behind its foreground spectators. Here the road turns inland so the rider can see the offshore rock opening before the bend. The rock strata use coloured vertices, and only the moored boats in the cove move with the swell. The coastal ride compresses the distance between Carvoeiro, Ponta da Piedade, Benagil and Cape St Vincent. [Photo and game credits](../../worlds/algarve/SOURCES.md) · [Caribana comparison](../caribana/README.md)

## Moving-frame measurement

The race crossed the arch, cave and cape during the 60-second sample from 0.12 to 0.95 km. The renderer submitted 120.04 frames/s, and independent display callbacks averaged 119.58/s. The p95 interval between submissions was 9.80 ms, the longest interval was 161.90 ms and draw calls peaked at 21. The average met the nominal 60 FPS criterion, with one long stall still present in the sample. Headed Chromium 159.0.8154.6 ran on an Apple M5 Pro with 24 GB RAM at 1024 × 768, DPR 1, Low/WebGL 2 and 4× CPU throttling after a nine-second warm-up. The GPU ran at its normal speed.

## Rider and camera review (#2457)

On the right bend the ghost and the rider overlapped the pale shoulder in the lower part of the view. The wider view shows both bikes against dark tarmac and leaves the bend visible. The coastal photographs show much stronger separation between water and sandstone than this particular turn does. The arch and turquoise water are clearer on the earlier headland approach above. The Lagos previews mostly show the beach.

Compare the [course brief](../../worlds/algarve/README.md), [credited photographs and game views](../../worlds/algarve/SOURCES.md) and three preview frames from [location footage](https://www.youtube.com/watch?v=-rqZ354fpJY). The previews provide context only. The game references informed the space around the bike.

| Race moment | Original camera | Revised camera |
| --- | --- | --- |
| Starting grid | [Before](2457-before-opening.jpg) | [After](2457-after-opening.jpg) |
| Busy section near 530 m | [Before](2457-before-busy.jpg) | [After](2457-after-busy.jpg) |
| First work interval | [Before](2457-before-effort.jpg) | [After](2457-after-effort.jpg) |

[Camera settings, shared cyclist checks and control tests](../race-effort.md) apply to these views.
