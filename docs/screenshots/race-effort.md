# Race effort on the tablet

## What changed

At 1024 × 768 the old chase camera placed the rear contact point 803–829 pixels from the top on the 17 starting grids from Algarve to Big Sur. The route panel starts at 610 pixels. The rider lost sight of the pedals and contact shadow just as a stage began.

The road camera now follows 4.25 m back at an eye height of 1.8 m. It advances 15 cm near a line during normal riding and stays at a fixed distance with reduced motion. This keeps the wheel in view without moving the HUD over the horizon. The oval at Aguascalientes uses 4.7 m to allow for banking. The change affects the view only. It adds no scene assets.

The paired JPEGs use the same production renderer, Low/WebGL 2, 1024 × 768 touch viewport, DPR 1, simulated bike, course and clock. The earlier views include the shared cadence, music and contact shadow fixes from #2455 and #2456. For #2457–#2469, #2471–#2486 and #2488–#2499 the second pair uses a scene offset one second into the ride. The HUD still shows actual elapsed time. The third pair advances through the warm-up without the offset. The bike reports 80 rpm initially and 85 rpm for the transition, independently of the prescribed aim.

## Checks

- [Race effort](../../frontend/e2e/race-effort.spec.ts) enters through Map Select and Race Setup with reduced motion. On the 17 new courses the rear tyre failed at the grid before the change. With the new camera it clears the route by at least 12 px at the grid, selected course landmarks and five metres before the finish.
- [Ride captures](../../frontend/e2e/perf/race-effort-views.perf.ts) check the first work interval against each plan. All 19 rides displayed the standings and correct targets, accepted a tap to raise resistance and Enter to lower it, played the local track at half volume and suspended it on pause. Set EFFORT_CAPTURE to check to exercise the controls without writing images.
- The same [cyclist and bike](caribana-parade/2487.md) serve these courses. That rig review measures hands, hips, knees and ankles against the model. The new crank checks follow the rendered ankle at each quarter of a complete revolution, then check coasting at zero cadence. Adelaide and Aguascalientes cover 80 and 100 rpm. Alpe covers 60, 75, 80, 90 and 100 rpm. Austin adds 78 and 120 rpm, Aubisque adds 70 rpm and Bay of Islands adds 85 and 110 rpm. Checking the full range of travel avoids a false failure when a quarter turn puts the foot at the same forward coordinate on opposite sides of the stroke. The [standing pose check](../../frontend/e2e/race-world-alpe.spec.ts) passed at 6,724 m with a 4 mm ankle tolerance. The [scene driver](../../frontend/projects/world/src/scene-driver.spec.ts) separates pedal rotation from distance travelled.
- A review of stills and simulated controls cannot establish rider comfort. Independent feedback on road visibility, cadence readability and camera movement remains outstanding.

## Blackpool through Campolongo

At the next 12 grids (#2475–#2486) the tyre projected to 642–824 px on the original camera. All 12 failed the 12 px gap. Eleven use the road settings above. Sa Calobra keeps its unshifted 60 degree lens, 2.1 m height and 24 m look-ahead. Increasing the following distance to 6.9 m preserves the opening under the knot bridge. All 12 passed the grid, landmark and finish checks. Fifteen separate tests cover local movement and pause.

All 12 also passed the work interval and controls checks. Blue Mountains plays its sound system only near Roots Yard and the second bend. The other 11 play their course tracks at half volume. The four-quarter crank measurement covers Blackpool at 75 and 95 rpm, Blue Mountains at 62, 87 and 108 rpm, the Bund at 80 and 105 rpm and Sa Calobra at 72 and 110 rpm.

## Central Park through Copenhagen

The original camera put the tyre at 672–840 px on the 12 opening grids. Both the grid and the busy stretch matter. Three courses also raise the camera or look up. The tests follow the kite festival and monument on the Tidal Basin loop, the train and skyline on Wabash, and the cenote and temple at Chichén Itzá with normal and reduced motion. All 15 clearance checks passed with the new framing.

The three raised paths retain their eye heights and use the standard vertical lens shift. Coney Island follows at 5 m. Copacabana and Copenhagen follow at 4.4 m. All 12 stage, control and audio checks passed. The crank checks cover the Tidal Basin loop at 63, 78, 85 and 110 rpm and Cliffside Coast at 70, 72 and 98 rpm.

## Cornish Harbour through Mount Etna

On all 12 grids the original contact point fell below the 768 px viewport, at 810 to 1,014 px. The 13 clearance checks now pass, including both Cypress overlooks with normal and reduced motion. All 28 local movement and pause tests passed. All 12 courses passed the stage target, resistance, music and pause checks. Measured pedal rotation and coasting passed at 65 and 100 rpm on Marine Drive and at 80 and 93 rpm on Etna.

Seven roads use the standard 4.25 m distance. Cypress follows at 4.4 m and eases back another 1.2 m as the eye rises 0.52 m at the overlooks. Reduced motion suppresses both changes. Dubai, Edinburgh, Engadin and Etna retain their elevated eye heights and follow at 5.35, 5.1, 5.55 and 5.2 m respectively. All use the standard 19% lens shift.

## Fenland through Grand Canyon

The original 12 grids projected the rear contact point 822 to 993 px down a 768 px screen. All 12 revised cameras cleared the route panel, including both banks and the Madison change at the Kuipke. The wider Ghent lens and 7.5 m look-ahead keep the next bend in view. The first revision on Fuji clipped the summit behind the header. With the 62 degree lens, 11% shift and 5.4 m following distance, sky separates the summit and header at Fifth Station.

All 12 stage, control and audio checks passed, including the dedicated Ghent Six-Day track. The crank checks cover Fish Hill at 50 and 100 rpm, Ghent at 80 and 120 rpm and Glastonbury at 65 and 104 rpm. All 48 movement, pause and viewpoint tests passed. Fuji passed its clearance, stage and three movement checks again with the revised lens.

## Col du Granit through Iten

Seven courses retain the standard chase. The paired frames for these roads record the review. On Hardknott the left shoulder projected to 193 px at 7,420 m, behind a panel ending at 248 px. The 7.5 m look-ahead cleared the panel in both motion modes. Havana keeps its 60 degree lens with an 11% shift. Hoover Dam follows at 4.9 m with the standard shift.

On Independence Pass and the Isle of Man the camera turns around the bike. The checks cover the return to the road as well as the centre of the view. Reduced motion skips the turn. The 12 course control checks, three cadence checks and 45 landmark checks passed before the final Hardknott adjustment. All five Hardknott checks passed again after the adjustment, including the fort gateway and 30% warning sign.

## Holi in Jaipur through Lake Louise

Before the changes, 23 of 24 camera checks failed. Nassau cleared the route in the landmark view, but reduced motion still changed the following distance at Parliament Square. On the other 11 courses the starting grid placed the contact point behind the route panel. At the first crater overlook on Kilauea it projected to 785 px on a 768 px screen.

All 24 checks passed with the revised lens shifts and camera turns. The 12 control and sound checks and 19 landmark tests passed. The crank checks covered Kona at 72 and 110 rpm, Koppenberg at 62 and 90 rpm and Kwaremont at 60 and 90 rpm. In the first revision at the crater, the glow was at 865 px while the standings started at 744 px. Looking further along the rim brought it between the panels. Both motion modes, stage controls, sound and landmark movement passed again after that change.

## Alto de Letras through Monaco

All 24 original camera checks failed at the grid. The back tyre landed between 638 and 733 px down the 768 px viewport. The 65 degree lens with 13% shift keeps the rider visible at the start. Each of six landmarks per course has a check in both motion modes.

At Santa Luzia the first pullback moved the camera behind a balcony despite the tyre projecting above the panel. The eye reached 7.06 m from the centre line on the exit. At both terraces the new view stays inside a 4.8 m arc. The clearance check covers the approach and exit.

All 24 camera checks, 12 stage and audio checks and 12 landmark tests passed. The cadence tests covered Mardi Gras and Miami from 60 to 110 rpm and Marrakech from 64 to 110 rpm. Both motion modes, controls, sound and moving landmarks passed again after the Lisbon correction.

## Montmartre through Okinawa

The original views projected the wheel between 667 and 738 px down the 768 px screen at the grid. The summit on Mount Washington and the steep bend on the Mur de Huy lost most of the rider behind the panels. The revised frames show the full bike and the road beneath it. On Okinawa the camera still rises to 3.9 m over the islets and cape and 5.4 m above the coral beach.

All 24 camera checks passed with six viewpoints per course in both motion modes. The 12 stage and audio checks and 12 movement and pause tests passed. Napa covered 60 and 100 rpm and Okinawa covered 80 and 110 rpm, including the transition to coasting.

## Oktoberfest through the Poggio

All 24 camera checks failed originally. Eleven starting grids placed the rear tyre 649–716 px down the screen. On Old Town Criterium the tyre dropped to 803 px at Cathedral Square. The new camera follows the rider’s lane on Overseas Highway and The Palouse, with both shoulders between Power and the standings. On Ffordd Pen Llech and the Poggio it follows the nearer slope through tight turns. The Poggio also holds the distance to the rider across the inside of the curve.

After the first adjustment 21 checks passed. The tyre still reached 610 px on Ffordd Pen Llech and 608 px on the Poggio. Both courses passed in both motion modes after correcting the bends. The 12 stage and sound checks and 25 landmark checks passed. Overseas Highway covered 60 and 120 rpm and Ffordd Pen Llech covered 60 and 80 rpm, including coasting.

The Old Town prompt still covered the bike with the route clear. The [scenery test](../../frontend/e2e/race-scenery.spec.ts) checks the rider, Power and interval with and without a refused key. At 1024 × 768 the panel now sits between Power and the interval.

## Prague through Santa Monica Pier

The starting grid put the tyre 648 to 653 px down the tablet on eleven courses. At Santa Monica the grid cleared the panel but the tyre reached 712 px at 8,490 m. The first camera adjustment brought the rider back into view but left a kiosk in front of the bike in Québec and feathers in front of it in Rio. Turning around the rider and keeping the eye inside the parade line cleared both. At Zahara the wider lens also keeps the tower below the race bar.

All 24 camera checks passed in the two motion modes along with 25 landmark checks and 12 stage and audio checks. The cadence checks covered Provence at 82 and 95 rpm, Rome at 80 and 120 rpm and Saguaro at 80 and 105 rpm.

The [contact checks](../../frontend/e2e/race-world-sun.spec.ts) failed on all twelve courses before correcting the surface height. They now pass on the raised road meshes, including both laps over the Dufferin deck and all four passes along the Rio runway. Independent rider feedback and moving tablet measurements remain pending.

## Sea Point through Calgary Stampede

All 24 original camera checks failed. With landmark views, the tyre reached 680 px at the Sea Point lighthouse and 772 px below the top of the screen near Passo Sella on Sella Ronda. In reduced motion all twelve views still moved toward the local landmark. The revised camera follows the road under reduced motion and turns around the cyclist in normal motion. On Seven Sisters the follow distance takes account of the curves across the downs.

At Corvara, repeated points behind the starting line left just 29 cm between the eye and the bike. A reversal after 12 m put a barrier across the rider. The [starting straight check](../../frontend/e2e/race-world-sellaronda.spec.ts) now covers the first 40 m in 4 m steps plus the finish. The rebuilt loop preserves all 17 stages, the 11.65 km length, 364 m of climbing and every elevation sample.

The first pass lost the subjects at the Serpentine, Fairy Pools, Songkran and Stampede when the rider drew level. The camera now holds each subject between the panels, leaving the boat and the falls clear of the jersey. Both camera modes passed for all twelve courses. The five raised-road checks, twelve stage and audio checks, twelve moving landmark tests and cadence checks for Passo Sella and South Beach passed. Independent feedback and moving tablet measurements remain pending.

## Moving tablet samples

Each section starts with a new race and the loaded course, scenery and cyclist. The simulated bike reports resistance 18 and 90 rpm every 500 ms. The [benchmark](../../frontend/e2e/perf/course-tablet.ts) waits for forward movement, warms up for nine seconds and then measures 60 seconds. The host uses Windows ARM64 and an Adreno X1-85 at 60 Hz. Chromium runs headed with 4× CPU throttling, trace recording off, Low/WebGL 2 and a 1024 × 768 touch viewport at DPR 1. CPU throttling leaves the host GPU at native speed.

Frame counts come from the renderer’s post-draw report. Display callbacks are measured separately. Both averages must round to at least 60 FPS. The p95, worst frame and longest consecutive stretch of frame intervals over 33.33 ms describe stutter. The longest hold measures time without forward movement, including at both ends of the sample. A hold of one second fails the test even if the display refreshes throughout it.
