# Adelaide Hills

These captures show the production Race view on low/WebGL 2, with the simulated bike at 90 rpm. Both runs use a 1024 × 768 viewport and include the HUD. The baseline build uses the previous world renderer and the new build uses the Adelaide course. The opening capture is taken when the renderer becomes visible. The other captures use the HUD’s distance, rounded to 0.01 km.

| Rider view | Before | Adelaide course | References |
| --- | --- | --- | --- |
| Village, near the start | ![Original bare road](before-opening.jpg) | ![Sandstone village and church steeple beyond the gum trees](after-opening.jpg) | real-01–02, 07–10, 13–15 and game-01, 04 |
| Vineyard bend, 0.10 km | ![Original road in the bare landscape](before-vineyard.jpg) | ![Pale trunks, vineyard rows and a dry verge beside white edge lines](after-vineyard.jpg) | real-03–06, 14 and game-02, 04–05 |
| Expo approach, 0.32 km | ![Original generic bend](before-expo.jpg) | ![Race-day crowd and orange expo tent on the approach](after-expo.jpg) | real-11–12 and game-01–03 |

The route uses the original 15 stages preserved in the repository’s GCN catalogue at commit `a9be36f6a`. The new race rides 17,110 m and climbs 265 m, including the 3 km Old Willunga climb immediately before the cool-down. Scenery is original Blender geometry. The course uses Caribana’s separate near and far silhouettes, locally specific landmarks, baked vertex shade and spatially grouped detail. Low retains the expo, vineyard, gum and village shapes. The game and real photographs remain credited in [the reference folder](../../worlds/adelaide/SOURCES.md).

The frame check runs the production app in headed Chromium with DPR 1, low/WebGL 2, 4× CPU throttle, a 9 s warm-up and 60 s of moving riding. It counts actual render submissions and browser animation frames. Two samples cross the vineyard expo and the expo on the Old Willunga climb. The climb sample starts the rendered course 13.75 km along the road, then advances it with the simulated bike. Run `npm run perf -- adelaide-tablet --headed` from `frontend/`. The measurement on an Apple M5 Pro MacBook Pro with 24 GB RAM describes the simulated tablet profile.

| Chromium | Sample | Course submissions/s | Display callbacks/s | p95 submission interval | Longest | Peak draw calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 159.0.8154.6, macOS arm64 | 0.12–0.95 km through the expo | 120.33 | 120.00 | 9.70 ms | 14.00 ms | 35 |
| 159.0.8154.6, macOS arm64 | 13.87–14.70 km through the hill expo | 120.66 | 119.99 | 9.60 ms | 17.50 ms | 29 |

The longest interval on the hill exceeded one 60 Hz frame. The measured average met the nominal 60 FPS criterion. These measurements do not establish the frame rate on a physical low-power tablet.

## Expo motion and ride continuity (#2062)

Compare the [opening](pennant-opening.jpg), [vineyard](pennant-vineyard.jpg) and [expo](pennant-expo.jpg) with the corresponding Adelaide course views above. These captures use the current race HUD. The pennant picks up the orange canopy in real-12, above the hats and outside the riding line as in game-03. Like Caribana’s flags, the folded cloth turns on the ride clock. The crowd remains baked on every tier. Only the approach within 160 m needs a pole and cloth, shared across the three expos.

On Windows ARM64 with a Qualcomm Adreno X1-85, headed Chromium 159.0.8154.6 at 60 Hz, run `npm run perf -- adelaide-tablet --headed --trace off` from the frontend workspace. Both samples used the production build, 1024 × 768, DPR 1, low/WebGL 2, 4× CPU throttling, a 9 s warm-up and 60 s at 90 rpm. The course report measures submissions and the longest gap between increases in rendered distance. Display callbacks are measured separately.

| Section | Submitted FPS | Display FPS | p95 | Longest frame | Peak calls | Longest gap in movement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vineyard, 0.12–0.95 km | 60.8004 | 59.8498 | 21.5 ms | 98.7 ms | 38 | 98.7 ms |
| Hill, 13.89–14.71 km | 60.6298 | 59.8833 | 23.7 ms | 90.3 ms | 39 | 90.3 ms |

Both averages meet the nominal 60 Hz assertion, with individual frames over budget. Before the clock fix the hill showed a 1,020.5 ms gap in movement even when the FPS assertions passed. A separate earlier run with Playwright trace recording enabled measured 59.42 submissions and 58.92 display callbacks per second on the hill. Trace recording is excluded from the table.

## The Willunga road · rider review (#2455)

Frames from [TNT Sports Cycling’s Willunga Hill highlights](https://www.youtube.com/watch?v=zvAMlP2x_bo) show riders between dry shoulders, scattered gum shade and roadside campers. Compare real-01–06 and game-01, 04 in the [credited references](../../worlds/adelaide/SOURCES.md). The 26 s approach keeps both the yellow bicycle and the moving orange pennant outside the racing line. The first effort shows the near edge line through the bend.

| 1024 × 768, low/WebGL 2 | Before (6b3d6b75a) | After |
| --- | --- | --- |
| Start | [Before](2455-before-opening.jpg) | [After](2455-after-opening.jpg) |
| Expo approach | [Before](2455-before-busy.jpg) | [After](2455-after-busy.jpg) |
| First work interval | [Before](2455-before-effort.jpg) | [After](2455-after-effort.jpg) |

The first priority was showing where the tyre meets the road. The original contact point projected below the tablet at the start. A 4.25 m following distance restores the wheel and its shadow. Reduced motion fixes the distance. The second priority was matching the rider’s effort. At 80 rpm the ankle previously missed its starting position by 106 mm after one turn. The race now drives the [same fitted rig and grip points](../caribana-parade/2487.md) from cadence, while the 0.34 m wheels turn with distance. The test tracks the loaded left ankle at 80 and 100 rpm and at rest.

The interval keeps the aim and target resistance in view through a pace change. The reported resistance stays in the stepper. The standings remain reachable by touch and Enter adjusts the target. [World music](../../world-music.md) plays Kulakovka’s *Indie Rock* at half volume, pauses when hidden or paused and releases the track on exit. These are automated checks and a review of captures. No independent rider comfort rating has been recorded.

Run `npm run perf -- adelaide-tablet --headed --trace off` against the production build. Both 60 s samples followed a 9 s moving warm-up. Chromium 159.0.8154.6 ran on Windows ARM64, Adreno X1-85 at 60 Hz, low/WebGL 2, 1024 × 768 touch, DPR 1, 4× CPU and 90 rpm. The offset applies to the scene only. Both samples passed the nominal 60 FPS check, with some frames over budget. These results describe this simulated workload.

| Section | Offset (m) | HUD km | Submitted FPS | Display FPS | p95 ms | Longest ms | Peak draw calls | Longest stationary ms |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vineyard expo | 0 | 0.12 km–0.95 km | 60.3607 | 59.8086 | 22.1 | 88.5 | 38 | 88.5 |
| Old Willunga Hill expo | 13750 | 0.12 km–0.95 km | 60.7280 | 59.8502 | 21.7 | 100.2 | 39 | 100.2 |
