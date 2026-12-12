# Aguascalientes Velodrome

The rider follows the 250 m measurement line for the ten stages of GCN’s *Olympic Pursuit Efforts*. The race covers 12.875 km in the same arena. The bends bank to 42° across the boards and the measurement line stays level. These 1024 × 768 captures use low detail, WebGL 2 and the solo race HUD.

| Rider position | Previous ride | Authored oval | Reference details |
| --- | --- | --- | --- |
| Start of the home straight | [Before](before-opening.jpg) | [After](after-opening.jpg) | Real 01, 04, 10, 11 and 15 inform the pine colour, board joints and stripe widths. Game 03–05 inform the contrast around the HUD. |
| First bend, about 65 m | [Before](before-bank.jpg) | [After](after-bank.jpg) | Real 02, 03, 05–07 and 12–14 inform the apron, turn profile and layered seating. Game 01–03 inform the turn sightline. |
| Opposite pursuit line, about 125 m | [Before](before-pursuit.jpg) | [After](after-pursuit.jpg) | Real 01, 08, 09 and 12–14 inform the pit rails, officials, overhead fixtures and far seats. |

As in Caribana, changing colour in the mesh gives small repeated surfaces depth on low detail. The near timber and paint move past faster than the infield pens and spectators. A single arena mesh set serves every lap. The photographed venues include other velodromes, so the geometry combines their track and enclosure details. [Reference credits](../../worlds/aguascalientes/SOURCES.md) · [Caribana rider views](../caribana/README.md)

## Moving-frame measurement

With the live timing faces, opposing rider, skinsuit, aero helmet and bell in view over the sample, the arena sustained 120.23 render submissions/s and 120.00 display callbacks/s over 60 seconds. The p95 interval was 9.70 ms, the longest interval was 17.40 ms and draw calls peaked at 29. The rider advanced from 0.12 to 0.95 km, crossing both straights and bends more than three times. Headed Chromium 159.0.8154.6 ran on an Apple M5 Pro with 24 GB RAM, at DPR 1 with 4× CPU throttling and nine seconds of warm-up. The GPU ran at its normal speed.

## The pursuit line · rider review (#2456)

Frames from [Ags Radio TV’s velodrome report](https://www.youtube.com/watch?v=VcH8-6KrHmk) show the pale continuous roof, elevated seating and steep track. Compare real-01–05, 10 and 15 with games 03–05 in the [credited references](../../worlds/aguascalientes/SOURCES.md). At 10 s the black measurement line, red sprint line and blue apron separate the two halves of the track. The camera retains restrained bank roll. The shadow now follows the 12° straights and 42° bends instead of crossing the timber horizontally.

| 1024 × 768, low/WebGL 2 | Before (6b3d6b75a) | After |
| --- | --- | --- |
| Start | [Before](2456-before-opening.jpg) | [After](2456-after-opening.jpg) |
| Opposite pursuit line | [Before](2456-before-busy.jpg) | [After](2456-after-busy.jpg) |
| First work interval | [Before](2456-before-effort.jpg) | [After](2456-after-effort.jpg) |

The first priority was showing where the tyre meets the road. The original contact point projected below the tablet at the start. A 4.7 m following distance restores the wheel and its shadow. Reduced motion fixes the distance. The second priority was matching the rider’s effort. At 80 rpm the ankle previously missed its starting position by 106 mm after one turn. The race now drives the [same fitted rig and grip points](../caribana-parade/2487.md) from cadence, while the 0.34 m wheels turn with distance. The test tracks the loaded left ankle at 80 and 100 rpm and at rest.

The interval keeps the aim and target resistance in view through a pace change. The reported resistance stays in the stepper. The standings remain reachable by touch and Enter adjusts the target. [World music](../../world-music.md) plays Sub_Clair’s *Latin Instrumental* at half volume, pauses when hidden or paused and releases the track on exit. These are automated checks and a review of captures. No independent rider comfort rating has been recorded.

Run `npm run perf -- aguascalientes-tablet --headed --trace off` against the production build. Both 60 s samples followed a 9 s moving warm-up. Chromium 159.0.8154.6 ran on Windows ARM64, Adreno X1-85 at 60 Hz, low/WebGL 2, 1024 × 768 touch, DPR 1, 4× CPU and 90 rpm. The offset applies to the scene only. Both samples passed the nominal 60 FPS check, with some frames over budget. These results describe this simulated workload.

| Section | Offset (m) | HUD km | Submitted FPS | Display FPS | p95 ms | Longest ms | Peak draw calls | Longest stationary ms |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| opening laps | 0 | 0.12 km–0.95 km | 60.6650 | 59.9002 | 22.3 | 62.3 | 29 | 62.3 |
| opposite pursuit straight | 125 | 0.14 km–0.96 km | 60.5610 | 59.9335 | 22.9 | 49.6 | 29 | 49.6 |
