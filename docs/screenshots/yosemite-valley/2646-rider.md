# Head balance when the pedals stop (#2646)

| Course and start | With accumulated tilt | With the correction applied once |
| --- | --- | --- |
| Yosemite Valley, 140 m | [Before](2646-yosemite-valley-before.jpg) | [After](2646-yosemite-valley-after.jpg) |
| Indianapolis Brickyard, 725 m | [Before](2646-indianapolis-brickyard-before.jpg) | [After](2646-indianapolis-brickyard-after.jpg) |

Chromium, Low WebGL 2, 1024 × 768, touch, DPR 1. Both races used 80 rpm,
90 rpm and then a stop. The HUD stays visible. With the pedals still, helmet
tilt from vertical changed from 0.012 to 0.214 radians at Yosemite and 0.253 to
0.982 on the banking over 768 ms. After the fix the changes were under 0.00005
radians at both locations. The tests check crank progress throughout.

The animation mixer can leave an unchanged bone alone. Reapplying lean to the
previous correction rotated the head further on every frame. The shared rider
now restores the local pose before sampling the next stroke and applies one
correction. At a held quarter turn over 180 isolated frames the local angle
remained at 0.516° instead of drifting to 92.82°. With both seated and standing
turns sampled at 30 keys, hand and ankle errors remained below 0.001 mm.
The Low isolated rider still submitted 12 draws and 5,021 triangles.
