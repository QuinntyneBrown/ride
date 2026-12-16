# Render the race world

## Course landscapes

Choose a palette, roadside and small set of local models in the individual course's landscape file. Place the models on the built terrain, with varied scale and spacing for planting and regular intervals for street furniture. Skip gaps beside water, steep drops and obstructed sites. Keep the track free. Preserve each venue's principal landmarks, night lighting and weather transitions. Use one Blender source library, with instancing in Three.js and a shorter drawing range on Low. Release model buffers, scene objects and materials when leaving the ride. Track arenas use trackside fixtures outside the banking.

Compare the original and updated chase views at the same landmarks with time, distance and crank phase held. Use the course's existing preview positions for the map and setup pictures.

## Course preview capture (#2667)

The Home Race tiles and Map Select rows use the catalogue thumbnail. Next ride and Race Setup use the full photo. Both views come from the course’s Low WebGL 2 chase camera. Each course chooses two landmarks in its opt-in views script. At each landmark, check that cadence and both targets are visible and the text contrast reaches 4.5 to 1 over both white and black scenery. Capture only the scene at the viewport scale. Always restore the panels and detach the capture session. Keep buttons and the route profile in HTML and SVG outside the JPEG.

Keep the jersey near the centre of the frame for the Victoria Harbour, Vienna, Westminster, Wicklow, Winnats, Winterlude and Yosemite thumbnails and setup photos. Capture Victoria Harbour at the clock approach (90 m) and the Symphony of Lights (9,180 m). For the remaining courses capture at 140 m and again at Stadtpark, Parliament, Glendalough, Hope Valley, the approach to the ice gallery or Half Dome. Verify offline Results for each course.

Use the Caribana band and waterfront for the offline check. Cache the app, start a solo race, cut the network and ride a 400 m fixture through both landmarks to Results. The rider sees the pending XP message. The full catalogue course keeps its original distance.

## Jersey weave and carbon frame (#2661)

Load the two Caribana WebPs with RiderBody for every course. Share the decoded images with each kit. Multiply the jersey pattern into the existing canvas before drawing the number. Blend the lifted carbon weave into the frame area of the wheel map, leaving the tyre strip separate. Dispose of the combined texture with the kit. A missing image leaves that part in its original colour. Keep pursuit and ghost materials, the baked turn and the initial application bundle unchanged.

## Shared rider finishes (#2668)

Load neutral WebP detail alongside the baked body. Reuse the original colours if a map is missing. Modulate only the shorts, helmet shell and tyre on existing meshes, using coordinates fixed to the resting geometry. Share the maps across riders and release them with the body. Check the Low WebGL 2 chase view against the Ibiza grid with the same clock, camera and rider. Keep the initial bundle unchanged and the baked hand and foot contacts within 4 mm.

## Ride One lessons (#2658)

Use one course cyclist kit for player and scene cyclists. Positive cadence carries the top pedal towards the front wheel (local −Z) for course and class riders. Sample the Blender clip, cranks and shoes at the same phase. A coarse body on the same bones, the moving shoes and crank and the bicycle cast the player's shadow wherever a directional light lights the rider, including at night without a street lamp layout. Draw their silhouette into a reusable 128–256 px target every two or three frames. Project it along that light onto a strip sampled at the actual lane and road profile, with firm tyre contacts and increasing blur above ground. Draw over paint and restore the main scene even if the pass fails. Preserve cheaper field silhouettes and the lamp system. Release targets, geometries, materials and skeletons with the scene.

The rendered paving can sit above the course centre line. Place the wheels and the projected shadow on the same surface. On the courses from Prague Old Town through Santa Monica Pier, use the authored paving height, including the raised deck from 4,490 to 4,892 m on each Québec lap. Keep road height corrections out of grade, progress, resistance and scoring. Read the road height without a per-frame geometry query. For roads with a crown use the lateral distance from the centre line and the same cross section as the road builder. The shadow strip follows the cross section at both edges. For level paving use a single offset. Beach Road sits 120 mm above the route, the Serpentine 90 mm, Seven Sisters 95 mm and San Francisco 100 mm. On Passo Sella the crown falls from 110 mm to 60 mm at the edge 3.85 m away. At 80 m and again in the busiest section, check that each tyre meets the paving within 20 mm and that the projected strip sits above the paving within 65 mm. Compare the bike and the actual projected strip against the pavement at rider height.

Share cached directional shadows on compatible daytime scenery. Use the road's metre coordinates for aggregate, repairs, worn tracks and shoulders, and the course haze colour for the distant transition. Keep custom materials and night lights. Ease the regular chase distance from the grid and into the finish with a minimum tyre clearance, preserving course overrides. Reduced motion uses the cruising distance.

Use paused-clock course views to review eight bearings relative to the sun, grid, bend, climb and finish at Low and High. Compare WebGL 2 with WebGPU when available. Keep review captures opt-in and report the backend actually used.

## Overview

Every map is a route through a 3D world. During a race the world fills the screen behind the
HUD and moves with the rider: the camera sits at the rider's place on the route and travels
forward at the rider's virtual speed. Other riders appear at their places in their jersey
colours; the ghost appears translucent gold.

Use RIDE on branded course signs and road paint. Keep the existing panel colours, local slogans and texture dimensions. See the [barrier mock](../../../mocks/pages/race/ride-barrier.html).

> **world** — lit, textured 3D scene of one map's route, drawn behind the race HUD

> **renderer tag** — label in the race top bar naming the GPU API that draws the world, "WebGPU" or "WebGL 2"

> **panorama** — still photograph of a map's world, shown when the browser can draw neither WebGPU nor WebGL 2

> **real-world scenery** — optional photorealistic 3D Tiles of a real place, streamed from Google Maps Platform with the rider's own key

The world is the heaviest part of the app. It loads only when a race opens, in its own lazy
chunk, and releases every GPU resource when the race ends. It draws with WebGPU where the
browser grants an adapter and with WebGL 2 otherwise, through one Three.js `WebGPURenderer`
(ADR 0020, ADR 0021). It stops drawing while the tab is hidden; the race clock and telemetry
carry on regardless (L2-133). Its detail is scaled to the device, cheap forms of each technique
first (AGENTS.md, Low-power rendering).

Some maps follow a real place. On those maps a scenery panel offers to stream the real place as
photorealistic 3D Tiles with a Google Maps Platform key the rider pastes. The key stays in the
browser and goes only to Google's Map Tiles API. If Google refuses the key, the built-in world
stays. From 1024 × 768, put the panel between Power and the interval, using the interval width.
Allow the title to wrap. Keep the prompt, any refusal and the credit off the rider at Cathedral Square.

### Adelaide Hills on the Willunga road

Use the standard course gearing for a listed distance of 17.11 km. This places the final two work stages across the full 3 km Old Willunga climb. Their original durations and cadence targets also determine the road lengths of all other stages at that gearing. The summit marks the start of the GCN cool-down.

The Adelaide world already specifies summer lighting, heat haze, grade and bends. Before this course was added, the Adelaide map fell through to the generic road. The catalogue now resolves its world to the authored Willunga course and opening panorama. The original class is *HIIT Fat Burn With Mitchelton-Scott*, preserved in `frontend/public/classes.json` at commit `a9be36f6a`. Its warm-up, each work and recovery, cool-down, cadence aims and target resistance supply the course stages.

The Race catalogue names the map. `MapRenderer` resolves its world through `course-worlds.ts` and loads the Blender GLB and centre line through `CourseRenderer` (ADRs 0034–0035). The existing renderer owns scene disposal and stage alignment. Low keeps the outlines of each landmark. The scene groups repeating vine faces and pale posts in spatial chunks with vertex-colour shade at the bases. The distant gulf is visible through gaps on the high ground.

| Rider view | Visible cues and art direction | Reference files in docs/worlds/adelaide |
| --- | --- | --- |
| Opening through the village | Sandstone church, verandahs and pale-trunked gums frame the vanishing point. Keep the spire visible above the HUD. | real-01, 02, 07–10, 13–15 and game-01, 04 |
| Moving between vineyards | Rows converge over the rise. Alternate leaf and post silhouettes against sun-dried grass. White edge lines and a gravel shoulder keep bends readable. A blue gulf sits behind the distant fields in midday haze. | real-03–06, 14 and game-02, 04–05 |
| Hill crowd and expo | The tall inflatable cycle and broad orange canopy rise above the barrier. Separate hat brims, camper vans and coolers by silhouette. Leave a clear racing line. | real-11–12 and game-01–03 |

Compare rider-height captures with `docs/screenshots/caribana/README.md` iterations 007 (landmark silhouette), 025 (sun and haze), 070–072 (vertex occlusion) and 098 (surface wear). Measure the busiest climb separately if the opening 60 s cannot reach it. L2-064 AC6–7 apply to the built-in course; optional streamed scenery remains governed by L2-066.

The baked crowd stays still. To give the expo movement without obscuring the road, place orange pennants above the approach barriers at the three expo sites in `adelaide.py` (365 m, 2,950 m and 180 m before the finish). Match the canopy in real-12 and the open sightline in game-03. Reuse a single pole and folded cloth mesh at the nearest site on both backends and every tier. Turn the cloth on the ride clock, holding its pose on pause and using time zero for reduced motion. Load with Adelaide only and dispose both meshes' resources on exit. Check the submitted cloth angle at each approach and repeat both tablet samples.

### Aguascalientes Velodrome

The original world supplied a light preset and training terrain. Map Select now includes the pursuit race. The course registry resolves it to the authored oval and the starting-straight capture supplies its panorama. The original GCN *Olympic Pursuit Efforts* is recorded in `frontend/public/classes.json` at commit `a9be36f6a`. The catalogue uses its recorded time, cadence and target resistance for each stage. On the velodrome, banking runs across the timber surface. The course follows the measurement line around the oval and the rider sees the other straight across the infield.

In a solo pursuit the ghost starts 125 m round the oval from the rider. The replay distance drives its position from that start line on every lap. The board and HUD use the race clock, including after a pause. Two suspended timing faces share one texture updated when the displayed second or lap changes. The official’s bell is mounted beside the home straight.

One authored arena serves every lap. The course centre line repeats for the distance prescribed by the class. Split the track into straights, entry transitions and banked bends. Reuse the same spatial geometry and materials on every lap, and dispose of them with the course. The dark rail and bright apron frame the near edge, officials and team bikes occupy the middle ground, and far seats sit under the continuous open-span roof. Vertex colour under the track rail, seat risers and roof trusses provides shade without an extra shadow pass.

| View from the saddle | Reference intent |
| --- | --- |
| Starting straight | Real 01, 04, 10, 11 and 15 show the low pursuit riding position and plank seams. Games 03–05 show where text and coloured boards remain visible around a rider HUD. |
| Banked turn | Real 02, 03, 05–07 and 12–14 show apron width, stripe separation, turn profile, fencing and the bowl in wide view. Games 01–03 inform legibility at speed. |
| Opposite straight | Real 01, 08, 09 and 12–14 distinguish the building setting, infield access, pit barriers and overhead fixtures. Keep a lap counter, timing display and spectators visible beyond the apron. |

The [world brief](../../../worlds/aguascalientes/README.md) identifies the local details. The indoor references include comparable venues. Preserve the Aguascalientes setting when interpreting them. Compare the actual race with Caribana’s depth layering, surface wear, colour-baked occlusion and geometry batching on the same low-tier tablet profile (L2-064, L2-065, L2-159 and L2-160).

### Algarve Cliffs

The existing Algarve light preset and grade profile establish late afternoon and rolling terrain. The map lacks a catalogue entry, an authored course and a fallback panorama. Restore the schedule from *Get Fit in 40* in the class catalogue at `a9be36f6a`. Map Select opens the race with that plan. The renderer resolves the map’s world to the Blender course, loads the road mesh and centre line on entry, and uses the captured starting road as the fallback. L2-064–066 and L2-159–160 apply.

| View | What the rider sees | References |
| --- | --- | --- |
| Opening above Carvoeiro | Blue-trimmed white houses and terracotta roofs step uphill above the beach. The road turns past umbrella pines and an ochre dirt path. | Real 05–07, 09–11 and 14. Game 01 and 02 show road-edge separation and silhouette scale. |
| Ponta da Piedade and Praia da Marinha | A low wall opens onto a pale beach. Eroded sandstone pillars have dark recesses under pale horizontal beds. The rider can see water through the arch, with small painted boats offshore. | Real 01–03, 08, 12 and 13. Game 03–04 inform framing beside a large moving rider. |
| Benagil and the cape | The course rounds the cave’s open crown. A red lantern above a white lighthouse carries the eye toward the headland while blue water and a distant coast remain below. | Real 04 and 15. Game 05 informs the readable outline against the horizon. |

Use original silhouettes, merged static materials and seeded scrub. Bake shallow ledge shade into rock vertices. Hold the offshore stacks and lighthouse visible beyond the roadside detail window. The boat movement should follow ride time and freeze on pause. Fit the sea, cliff and road heights to the same centre line so an effort adds climbing without letting the road leave its headland. Keep landforms recognizable at Low. Measure submitted frames as well as display callbacks during a moving sample across the cove. Dispose through the course renderer on exit. The route compresses several Algarve landmarks into one ride.

### Alpe d’Huez

The existing world profile sets the light and a generic repeating bend. The actual race needs a catalogue entry, distinct switchbacks along the length of the course and a panorama. Map Select loads the race for the GCN *Elevate Your Climbing Power* class, recovered from `a9be36f6a`. The class clock preserves its stages. Power moves the race rider up the road. The final cool-down continues through the resort.

| Rider viewpoint | Course design | Evidence |
| --- | --- | --- |
| Valley and the first ramp | Bourg-d’Oisans on the valley floor, lower trees and campers beside the first wall, pale kerb and a readable sign for bend 21. Paint follows the tarmac. | Real 01, 02, 10 and 14. Games 01–03 inform corner markings and approach scale. |
| Bend 7 | A wall on the outside of the bend, motorhomes and flags above it. Orange-clad spectators line the inside by Saint-Ferréol. Leave the church visible through the moving smoke. | Real 03–09 show crowd spacing, writing and flags. Real 11 informs the church silhouette. |
| Resort approach | Changing elevation reveals lower stretches of road and the Oisans valley. Distant snow-streaked ridges remain in view behind timber chalets and the lift. | Real 12–15 and games 04–05 show the contrast and depth between green foreground and distant snow. |

One centre line carries the 21 bends. Give each sign and its hairpin the same course distance in the source so they stay aligned through a layout change. Use the original winners attached to the bends. The official tourism records identify the stage winners and the church at bend 7. [Alpe d’Huez stage winners](https://www.alpedhuez.com/fr/activites/activites-ete/velo/les-vainqueurs-du-tour-a-lalpe-dhuez/) · [Oz-en-Oisans route guide](https://www.oz-en-oisans.com/summer/discover/our-must-haves/the-21-bends-of-alpe-dhuez/)

Batch roadside spectators by location. Keep the snowy ridge separate so it stays visible across the valley. The opening, Dutch Corner and upper resort views retain the existing race HUD. Compare the low-detail profile against Caribana’s near crowds and separate skyline. Time the moving world around Dutch Corner and release the models with the course.

### Amsterdam Canals

The existing AmsterdamStreet scene contains the Westertoren, the three gable profiles, an angler, cyclists, planted arks and moving tour boats. Riders praised its look and the way it rides in [#903](https://github.com/QuinntyneBrown/ride/issues/903). The backend catalogue lacks an Amsterdam race. Use the existing views in [the rendering history](../../../screenshots/amsterdam/README.md) as the baseline. Map Select opens Herengracht. The course loader requests the Blender model and centre line on entry (ADRs 0030, 0034 and 0035). The nine stages recovered from catalogue revision `a9be36f6a` supply 20 minutes and 8 km of riding. Keep the canal level across bridge approaches by shaping the raised pavement independently.

| View from the saddle | Proportions and detail to retain | References |
| --- | --- | --- |
| Opening quay | Show water between the bike rail and opposite houses. Let the elm canopy frame the cornices. Each frontage is only a few sash windows wide. | Real 01, 03, 05–07, 09 and 10. Game 01 for the opening across water, games 02 and 04 for house height behind the rider. |
| Moving along the moorings | Low, planted ark roofs leave the opposite shore visible. An open launch and a glass tour boat clear the arches. Dapple the red path and preserve the dark three-cross bollards. | Real 10–13. Games 03 and 05 for contrast around a moving cyclist. |
| Bridge approach | Separate the brick arch, its reflection, the iron rail and the moving everyday cyclists. Keep whole bicycle silhouettes at the nearest railing and simplify the distant rows. | Real 02, 04, 08, 13–15. Games 01, 03 and 04 for the approach sightline. |

As at Caribana, bake static wear, contact shadows and far façades into batched geometry. Keep the skyline separate. Time resident traffic from the ride clock, freeze secondary motion for reduced motion, and release the scene with the race. Measure the opening and a moving bridge sample on Low/WebGL 2 with the standard 4× CPU throttle, 9-second warm-up and 60-second ride. Record actual rendering, intervals, draw calls, moving distance and device alongside paired HUD captures.

### Els Àngels, Girona

The existing class scene recycles a wooded climb past a masia. Earlier rider views show the town nearly hidden by trees, and document a fix that held the Pyrenees still as the road turned. Preserve the stripped cork trunks, white bend posts and fixed horizon. Give the start its own riverfront and bring the sanctuary up to rider scale at the finish. [Earlier views](../../../screenshots/angels/README.md)

Map Select takes the rider through Race Start into the lazy course renderer. The backend catalogue and Blender input share the 22 archived stages of GCN’s *Drop Ollie at All Costs*, video `yOJ56kSnsQw`, with a three-second offset. The 40-minute course covers 17.05 km at the prescribed cadences. Sample the same centre line for the road, roadside walls, training groups and camera so all four follow the grade through a bend.

| Rider viewpoint | Source and art direction |
| --- | --- |
| Onyar riverfront | Real 13–14 show coloured, closely packed homes reflected beneath the cathedral. Separate the water, stepped roofline and tower in depth. Game 02 uses a lit road edge to reveal the exit of a bend. |
| Masies and forest | Real 01–03 and 05 give the scale and spacing of groups. Real 09–12 distinguish bare cork trunks, rounded oaks, umbrella pines and ochre farm walls. Game 01, 03 and 05 show how to frame a rider against trees without obscuring the road. |
| Open bends | Real 07–08 layer the Gavarres beyond the sunlit shoulder. Keep the Pyrenees on a fixed background mesh. Use metre stones and hand-painted names to mark progress. Game 04 keeps the horizon readable above the riders. |
| Sanctuary | Real 04 shows a pale, plain gable, round opening and framed portal beside a long building. Real 06 supplies the shaded terrace. Open the trees to a view of the coastal plain using real 15. |

Bake original vertex-coloured masonry, canopy shadows and distant hills. Merge static objects by material and section. Keep a bounded training group, updated from elapsed ride time and removed with its geometry on exit. On Low retain the cathedral, sanctuary, group, road paint and open views. Take paired rider screenshots at town, forest and summit. Measure submitted and display frames through separate 60-second samples at the town and training group on Low, recording p95, longest interval and draw calls. [Reference credits](../../../worlds/angels/SOURCES.md)

### Angkor Temples

The earlier World Ride scene has tiered towers, lotus flowers, monks, tuk-tuks and tall dipterocarps. Its first pass obscured the temple in fog. Keep the taller trees riders singled out, with the broad crown above long, exposed trunks, and preserve an opening across the water. [Rider feedback #929](https://github.com/QuinntyneBrown/ride/issues/929) · [Earlier rider view](../../../screenshots/angkor/README.md)

Map Select serves Temple Road from the catalogue. Race Start loads the world library, which loads the Blender centre line and mesh only when the race opens. The archive at `a9be36f6a` records 17 stages for *60 Minute Reverse Pyramid* (`7gxwfezzqdQ`, three-second sync offset). Its stages total **59:00** at the recorded durations and 25.15 km at their target cadences. Retain the published class title. Preserve the actual stages.

| View | Geometry and lighting at rider height | References |
| --- | --- | --- |
| Moat and Angkor Wat | Offset the five tapered towers so the side pairs read separately against the opening sky. Mirror their dark bases below a level waterline and keep mist close to the surface. | Real 04, 05 and 07. Game 01 demonstrates the clearance around a landmark behind a cyclist. |
| Jungle road | Alternate tall trunks and dense understory along narrow tarmac. Leave red dust at both shoulders. Reveal monks, small stalls and moving road users between trees. | Real 02, 03 and 15. Games 02, 04 and 05 show road width and openings under dense canopy. |
| South Gate and Bayon | Frame the opening with two guardian rows and naga rails. Model the brow, eyelids, projecting nose and mouth as broad planes that catch the dawn light. | Real 01, 06, 08–11 and 14. Games 01 and 03 show the sightline with a cyclist in the foreground. |
| Ta Prohm | Carry pale flaring roots over stone lintels and down the broken sandstone coursing. | Real 12–13. Game 05 shows how intersecting trunk silhouettes read in motion. |

Keep campus landmarks fixed in the middle distance. Bake distant silhouettes, stone recesses and reflections. Bound the number of moving road users, share the static materials, and release GPU resources when the rider leaves the race. Compare HUD-visible opening, moving and gate views with the earlier ride. The benchmark uses separate one-minute moving samples after a nine-second warm-up with CPU throttled 4× at 1024 × 768, DPR 1, Low/WebGL 2. Record submitted frame intervals independently of display callbacks. [Reference credits](../../../worlds/angkor/SOURCES.md)

### Angliru

The class scene already has grooved slabs, painted words, fans, flags, livestock, a hórreo and drifting mist. Its visual history records an earlier correction from flat slabs of fog to soft cloud. Keep the cloud soft and the pasture open. The race needs a continuous, measurable ramp, identifiable camper vans, kilometre signs and a summit distinct from the earlier looping corridor. [Earlier rider view](../../../screenshots/angliru/README.md)

Map Select opens the Angliru race and loads the centre line and model with the lazy course renderer. The 21 archived stages of GCN’s *5 Gruelling Minutes* (video `vNcY0mcq4PU`) last 40:00. Their target cadences determine a 17.625 km course. Reserve the 23.5% pitch for a hard work stage near the summit, smooth both transitions and sample that pitch from the baked centre line. Publish uniformly spaced heights from the same bake in the catalogue, so the route panel can show grade and climbing by ridden distance even when the panorama replaces the 3D view. Place painted slogans, runners and flags against the same road tangent as the cyclist. Keep local scene elevation relative to the course and identify the real summit elevation on its sign.

| Section | Rider-height art direction | References |
| --- | --- | --- |
| Lower woods | Shade the narrow tarmac with beech and chestnut crowns. White paint shows the way through darker sections. | Real 01–03 and 07. Games 03 and 05 show canopy height and rider contrast. |
| Open pasture | Stone walls separate the road from brown cattle, black and white horses, a barn and its raised grain store. Keep a clear view past the nearest field to the pale crags. | Real 04, 08–15. Game 04 puts the climbing group in silhouette against a brighter valley. |
| Cueña les Cabres | Expose grooves, wet patches, painted names and the 23.5% sign from the saddle. Leave the riding line clear between fans, cross flags and vans. | Real 01–03 and 05. Games 01 and 02 show the scale of painted letters and the readability of a rider in mist. |
| Summit | The road emerges into bare pasture and limestone under moving low cloud. The metre and elevation markers sit inside the rider’s view. | Real 04–06 and 10–15, with game 04 for sightlines over the shoulder. |

Batch static scenery and reuse a bounded set of animated spectators. Bake the concrete and stone detail, keep the distant ridge fixed and release scene-owned resources on departure. Match opening, pasture, crux and summit rider views. Measure actual frame submissions separately from display callbacks across the lower road and busiest crowd for one minute after nine seconds of warm-up at 1024 × 768, DPR 1, 4× CPU throttle and Low/WebGL 2. [Reference credits](../../../worlds/angliru/SOURCES.md)

### Antwerp Port Sprint

Map Select opens Scheldt Quays. The race requests the Antwerp centre line and GLB through the lazy course renderer. GCN’s *Lead Out Efforts Into Full Sprints* lasts 50 minutes over 17 stages (video `vZ-7ciRpO5s`, sync offset 3 seconds). The class determines 20.9 km at target cadence. Retain the working port, moored shipping, red kite, skyline and moving finish scene that the rider praised in [issue 928](https://github.com/QuinntyneBrown/ride/issues/928).

| Rider view | Original models and reference details | Game reference |
| --- | --- | --- |
| Scheldt approach | Place Het Steen’s pointed roofs, crenellations and round towers beside the quay. Bollards, a wide river, embedded rails and the open steel hangar reveal depth. Real 02, 03, 05–08. | Game 05 shows the sightline past a moving rider. |
| Willemdok | Open a basin between the camera and the winding bands of the MAS. Change the orientation of each sandstone storey around a strip of green-grey glass. Beyond the marina, retain the irregular brick bays of the Red Star Line sheds. Real 04, 09, 10, 13, 15. | Games 01 and 02 give the scale and lateral separation of the riders. |
| Lock and Port House | A single triangulated blue-glass volume projects past the old fire station on its inclined support. The lock railing, barriers and bridge pivot pass close in front. Real 01 and 14 give its side and end elevations. | Game 03 gives the relative size of a gate above the HUD. |
| Port sprint | Keep cranes, gantry trolleys and containers at several distances across the open docks. Buses and fans behind barriers lead towards the kite. Flags and an echelon follow ride time. Real 03, 08, 11–13. | Game 04 gives the bunch-sprint framing. |

Keep the cathedral and far port fixed as in Caribana’s skyline. Batch repeated rails, container corrugations and quay furniture by road section. Share moving riders and flag resources, release them on leaving and retain the echelon on Low. Capture matched views on the quay, by the MAS, at the bridge and in the sprint. Measure 60 seconds of submitted frames after nine seconds of warm-up at the opening and in the sprint on 1024 × 768, DPR 1, Low/WebGL 2 and 4× CPU throttle. [Credited references](../../../worlds/antwerp/SOURCES.md)

### Arenberg Forest

Map Select opens Trouée d’Arenberg. Fetch the map’s own centre line and Blender scene only after race entry. The archived GCN class *Don’t Get Dropped* begins three seconds into `CXuq9avimC4`, lasts 25 minutes and has 22 stages. Its target cadences place the finish at 10.725 km. The 2.4 km sector occupies part of the class route. Give it a single straight heading, an approach at Wallers, and a distinct exit back to tarmac.

| View | Fixed geometry and moving action | Reference cues |
| --- | --- | --- |
| Mine approach | The brick works, two sheaves and slanted steel legs of the winding tower stand above the approach. Keep their silhouette distinct from the railway bridge and its parapet. | Real 02, 03, 10 and 11. Game 03 frames the bridge above the rider. |
| Entrance | A sign marks the sector name and five-star rating. Metal barriers carry banners with crowds immediately behind. A commissaire moto travels along the road before a team car. | Real 01, 05–09. Games 01 and 05 show the relative scale of riders, barriers and overhead signage. |
| Forest | Crown the road towards its centre. Give the stones chipped shoulders, irregular widths and dark wet joints. Muddy tracks run outside the pavé. Alternate mature oak and birch crowns so nearer trees cross the distant trunks. | Real 04, 12–15. Game 02 shows riding through airborne grit. Game 04 shows how the foliage frames the road. |

Caribana separates its fixed skyline from moving street subjects. The mine and bridge stay fixed. Keep the two convoy vehicles bounded and time their translation to the ride clock. Batch tree sections, use a repeatable original stone texture at physical scale and release all owned geometry and textures on leaving. Capture matching approach, entrance, forest and exit views. Measure a minute at the entrance and in the forest after nine seconds of warm-up on 1024 × 768, DPR 1, 4× CPU throttle and Low/WebGL 2. [Reference credits](../../../worlds/arenberg/SOURCES.md)

### Philadelphia Art Museum Steps

Map Select opens Benjamin Franklin Parkway. The race lazy-loads the museum course and the class centre line from the same origin as the ride app. GCN’s archived *HIIT Leg Buster* (`fEKKHAEg_B8`) has 16 stages and lasts 19:40. At each target cadence the seven work stages end on the museum terrace. Sample the baked centre line every five metres for the route panel. Set the museum, statue, fountain and skyline once in world coordinates. Vary the length of the park circuits to preserve the original stage distances.

| Rider view | Physical arrangement | Source evidence |
| --- | --- | --- |
| Parkway and Logan Circle | Plane trees, grass medians and national flags narrow in perspective. Swann Fountain’s bronze figures sit below separate upright and arcing jets. | Real 01, 03–05, 15. Game 03 gives the travelling group’s scale. |
| Eakins Oval | The equestrian Washington Monument stands on a tiered plinth, below the limestone museum and above the broad lawn. Keep a clear frontal view into the steps. | Real 02, 06–09 and 13. Games 01–02 show a landmark’s scale against the rider. |
| The steps | Model all 72 granite risers, the landings, shaded column recesses and symmetrical wings. The rider follows a smooth surface through the stair centre. Runners use the adjacent flights, with a raised-arm bronze figure on a plinth at the foot. | Real 07–12. Games 01 and 05 keep a near human subject readable in a low-angle landmark view. |
| Return circuit | Show City Hall with William Penn, the tower crowns and the boulevard behind the museum-bound rider when the route turns back. Share the same portico and flagpoles on each approach. | Real 03, 05 and 14. Game 04 gives skyline separation. |

Use Caribana’s fixed skyline and batched street furniture. Separate the bronze and sandstone silhouettes using baked shading, keep flags and a bounded group of runners on the ride clock and dispose of their shared resources on exit. Match the opening, fountain, monument, steps and return views with the HUD visible. Measure moving world submissions on the Parkway and museum approach for a minute after nine seconds of warm-up at 1024 × 768, DPR 1, 4× CPU throttle, Low/WebGL 2. [Reference credits](../../../worlds/artmuseum/SOURCES.md)

### Atacama Desert

The existing street repeats the shore, birds, boardwalk and truck every 360 metres. Preserve the fixed silhouette of Licancabur from the earlier ride. Give Chaxa, the eroded valley and Miscanti separate locations. The race catalogue resolves the GCN class to its own course GLB and centre line under `courses/atacama`. [Earlier rider views](https://github.com/QuinntyneBrown/ride/pull/765)

| Viewpoint | Rider-height landmarks | Reference decisions |
| --- | --- | --- |
| Open salar | A narrow ribbon of charcoal tarmac with broken edge paint divides an open crust. The cone stands clear of the distant range. | Real 01–06, 12 and 14 give salt colours, road proportions and volcano taper. Games 01, 02 and 05 separate the road from distant relief. |
| Chaxa | Distinct pink waders feed along the irregular wet margin of a shallow blue lagoon. | Real 07–09 and 15 show pale flanks, black wing tips and salt banks. Game 04 gives legibility against a rider. |
| Valle de la Luna | Scalloped strata, short shadowed gullies and wind-cut dunes break the ochre and violet middle ground. | Real 10–11 and game 03 establish the layered relief. |
| Miscanti | A second broad blue lagoon below the peaks. Sparse yellow grass and grazing vicuñas occupy the dry bank. | Real 02 and 13–15. Game 05 keeps mountains visible above the rider. |

Bake chunked local landforms, using original salt and rock colours. Keep the distant Andes fixed like Caribana’s skyline. Animate a bounded group of feeding birds on the ride clock, hold their pose on pause, honour reduced motion and dispose of geometry and materials on exit. Measure actual render submissions over the open salar and at Chaxa for 60 moving seconds after 9 seconds of warm-up on Low/WebGL2, 1024 × 768 and 4× CPU throttle. [Credits](../../../worlds/atacama/SOURCES.md)

### Atlantic Ocean Road

The initial world has its own sky and terrain settings. The shared street supplies roadside posts and the race catalogue has no Atlantic Ocean Road entry. Restore GCN Training’s nine-stage class and make Map Select start the lazy `atlanticroad` course. Place bridge supports and deck rails from the same sampled centre line as the wheels. Build the open map from the archived video timing.

| View | Shape, lighting and reference decisions |
| --- | --- |
| Low approach | Run a low fill embankment across the water, with irregular rock and steel posts close enough to read at speed. Real 05, 10, 11 and 14 give the height of the road above the sea. Games 02 and 05 show the contrast between deck and water. |
| Storseisundet | Use a rising reverse curve, deeper concrete haunches over the middle piers, a thinner centre span and a descending roadway hidden behind the crest. Real 01–04 and 06–09 define the approach silhouette. Game 01 keeps open sky behind a bridge. |
| Fishing spans | Raise a pedestrian walkway outside the road rail with several anglers looking down at the sea. Paint red timber cabins and white trim on the islands. Real 12–15 and games 03–04 establish the scale of skerries, figures and shoreline. |
| Changing weather | Separate the near foam and spray from low islands and fixed grey mainland peaks, following Caribana’s foreground and skyline. Real 05, 08, 10, 13–15 show the open water and horizon. |

Bake the embankment, cut rock and original bridge components in course chunks. Use shared bounded spray geometry on the race clock, with reduced-motion and pause handling. Capture matched rider positions on the causeway, below the cantilever, at its crest and on the fishing walkways. Measure real draws through the opening and busy bridge after nine seconds of warm-up for sixty moving seconds each on the simulated tablet. [Reference credits](../../../worlds/atlanticroad/SOURCES.md)

### Col d’Aubisque

The original shared street sets the Pyrenean palette but lacks a physical balcony, a summit and a race catalogue entry. Map Select loads `courses/aubisque.glb` and its own centre line through the lazy race world. Use GCN’s original 37 stages. The title says 35 minutes and the stage durations total 33. The neighbouring passes and the finish stay fixed in the world.

| From the saddle | Original reference decisions |
| --- | --- |
| Col du Soulor | Timber chalet, direction signs and open green slopes. Real 05, 07, 09, 11, 12 and 15 give the pasture and slate roofs. Games 03 and 05 give the scale of a cyclist beside the pass. |
| Cirque du Litor | Follow the cliff on one side, with low irregular stone blocks and a deep view into the Ouzom valley on the other. Two rough-hewn rock portals interrupt the balcony. Real 01, 12, 14 and 15 inform the skyline, road width and continuous cliff strata. Games 01 and 02 show the rock edge from riding height. |
| Livestock and weather | Horses hold a long neck above the rider, cattle have a lower, broad silhouette and sheep stay small in the pasture. Follow the placement of road users and animals in real 02, 04, 10 and 11. Use low cloud at different depths and preserve a clear travel line. |
| Summit | The col sign, café, parking area and visitors sit under the high ridge. The three giant bikes have open wheels and recognisable yellow, green and dotted frames. Real 03, 06, 08 and 13 and game 04 set relative scale. |

Use an independent fixed skyline and a bounded animated foreground, as Caribana does. Bake rock and road into chunks, share materials across livestock and reuse cloud sprites on ride time. Hold motion when paused, support reduced motion and release every GPU resource on exit. Capture matched race views through Soulor, the cliff, a tunnel, livestock and the summit. Measure submitted frames on Low/WebGL2, 1024 × 768, DPR 1 and 4× CPU throttle, with a nine-second warm-up and two moving sixty-second samples. [Reference credits](../../../worlds/aubisque/SOURCES.md)

### Sixth Street, Austin

Map Select loads the closed street through the lazy race world. The original GCN Training class supplies all 39 stages. Race distance fixes the position of each intersection. Reserve the centre of the street for racing and use the old buildings to frame the Driskill, the Ritz and the distant glass crown.

| From the rider’s saddle | Local appearance and motion |
| --- | --- |
| Brazos Street | Model the Driskill corner in pale stone with curved window heads, heavy cornices and balustrades. Set the Frost Bank crown behind the blocks. Real 03, 07, 10 and 11 establish scale. Games 01 and 03 show the viewing angle between buildings. |
| The Ritz and clubs | Use a projecting red vertical RITZ sign, parallel warm bulbs and recessed stage doors. A guitarist strums and a drummer lifts the sticks on ride time. Real 01, 02, 08 and 13 and games 02 and 04 guide sign legibility. |
| Barricaded festival blocks | Follow real 04, 05, 06 and 14 for star-and-wire spans, pools of lamplight and cross-street streaks. Batch revellers behind metal barriers and near open stage windows. Place food trucks, pedicabs and festival banners along the curb. |
| East Sixth | Vary painted brick bays, low cornices, mural walls and neon accents with architecture from real 09, 12 and 15. Game 05 shows how tall illuminated signs frame a travelling cyclist. |

Bake static surfaces in distance chunks with vertex shade beneath awnings. Keep the skyline in a separate fixed mesh. Share geometries for the active band and crowd, update their poses from ride time, respect reduced motion and dispose the batch when leaving. Compare matched rider views and measure two moving 60-second samples on Low/WebGL2 at 1024 × 768 with 4× CPU throttling. [Reference credits](../../../worlds/austin/SOURCES.md)

### Bathsheba, Barbados

Align an original trade-wind panorama to world bearings. Blend distant ocean into the animated water, keep shaded pasture and surf in front and let the sun project the actual buildings and palms onto the road. Cache a short section of static shadows and refresh it as the rider travels. Keep moving tyre contact independent of that cache. Cross pairs of cutout leaf sprays on tapered trunks, with sea grape and wild grass below, using one original foliage atlas for the route.

For #2470 use the race interval target line and centred climb callout from Caribana. Play Bathsheba’s own track with the world music setting. Feed measured rpm to the baked pedal stroke and retain distance for wheel rotation. Pull the chase camera back at constant offset to show the tyre contact on the tablet. Bake sunlit shoulder strips and undercut coral into the Blender course. Reuse the reef’s foam texture for a bounded, ride-clock wash around the rock bases.

The race follows the East Coast Road, with the Atlantic on one side and the eroded hills on the other. Map Select uses a baked centre line derived from the nine stages of GCN Training’s *Take It Easy*. Fix rocks, boats, houses and the inland ridges in world space. The changing sightline reveals the bay as the coast road rounds the headland.

| Place | Original visual decisions |
| --- | --- |
| Coast road and village | Roads in real 02, 03 and 12 have narrow shoulders, little paint and palms at different inclinations. Real 06, 11 and 14 inform the rum shop lettering, shutter colours and veranda proportions. Games 01 and 03 show the clear riding corridor. |
| Soup Bowl | Real 04 and 05 show rough pale caps over darker stems, softened by erosion at the waterline. Real 08, 09 and game 05 give the open sightline over the surf. Place the largest rock ahead of the near sea wall, with lower rocks farther offshore. |
| Beach and reef | Real 07, 08 and 13 and game 02 give the white-gold sand and contrast between the reef pools and deeper Atlantic. Shoreward breakers curl around exposed rock and fade toward the beach. Set painted fishing boats above the wash. |
| East coast hills | Real 01, 10 and 15 give receding headlands and broken green slopes. Keep the inland ridge fixed and haze distant coastal spurs. Game 04 separates close palm fronds from the clear blue sky. |

Bake houses, trees, shore walls and the distant landscape. Use bounded shared geometry for foam and trade-wind spray, running on ride time. Hold motion on pause, respect reduced motion and release render resources on exit. Compare matched views through the rider HUD and sample two moving minutes on Low/WebGL2 at 1024 × 768, DPR 1 and 4× CPU throttle. [Reference credits](../../../worlds/bathsheba/SOURCES.md)

### Bay of Islands Group Ride

The course links riding views of Paihia, Waitangi and Russell in an original composite route. Map Select launches the normal solo or bunch race. Use GCN’s original 23 stages and stage durations. Place native trees close enough for their branch structure to pass overhead. Keep Russell’s white houses, Paihia’s wharf and the offshore rock islands fixed as the rider travels along the bays.

| Rider view | Shape, materials and light |
| --- | --- |
| Paihia waterfront | Real 01, 02, 05 and 07 give low commercial façades, piles, rails and the wharf roof. Game 02 sets the rider-height view of the pier. A passenger ferry crosses offshore with a wake. |
| Sheltered bays | Use the exposed rocky base, irregular bush crown and cove colours from real 08–10 and 14. Games 03 and 04 establish sky visibility and the distance between the nearest boats and the hills. |
| Waitangi | Real 11–13 give the carved red gable, open flagstaff lawn, simple bridge deck and moored tall ship. Preserve an unobstructed view towards the lawn. Game 05 gives the space occupied by a passing bunch. |
| Russell | Real 03, 04 and 06 set the broad overhanging trees, white weatherboard fronts and waterfront proportions. Real 15 guides sunset over the water framed by dark pohutukawa branches. Game 01 keeps the street legible from the saddle. |

Use a separate hazed island silhouette, chunked road furniture, shared yacht geometry and a bounded ferry drawn by the lazy world renderer. Stop vessel motion on pause and honour reduced motion. Dispose of the vessel batch, materials, wake texture and light state on exit. Compare matched locations and measure two moving one-minute samples after nine seconds of warm-up at Low/WebGL2, 1024 × 768, DPR 1 and 4× CPU throttling. [Reference credits](../../../worlds/bayofislands/SOURCES.md)

### Beach Road, Melbourne

Ride the sweeping bayside road from the St Kilda pier past Brighton’s bathing boxes and the sandstone reef at Beaumaris. The GCN class supplies all 48 stage timings and targets. The map’s physical centre line anchors bike-lane paint, the foreshore route and the club bunch. A rider can follow the normal solo, bot or live entry.

| From the road | References and original geometry |
| --- | --- |
| St Kilda | Real 05, 06 and 10 show the long piled deck, rail height, curved lamps and pavilion. Game 05 provides the approaching pier sightline. Warm the sky at the final pier using real 14. |
| Brighton | Real 03, 04 and 07 give the peaked roofs, narrow timber façades, coloured stripes and hut spacing. Put the boxes on the sand below the road. Game 02 establishes scale at riding speed. |
| Bunch and clifftop path | Use real 01, 02, 11, 13 and 15 for the bay curve, shared path, scrub and tall Norfolk pines. Game 01 shows spacing between working cyclists. |
| Ricketts Point | Real 08 and 12 show the low rock shelves and shallow pools; real 09 sets the shape of the distant city. Games 03 and 04 place the rider against the horizon under changing light. |

Keep the CBD fixed beyond the water. Bake the repeated boards, gables, pier and lamps in chunks. Use the existing course cyclist kit for the club bunch, share its geometry, keep rider count bounded and update turns and pedalling on ride time. Release resources when leaving. Compare matched captures and record actual draws at Low/WebGL2 with a 1024 × 768 tablet, DPR 1, CPU at 4× throttle and two moving sixty-second samples. [Reference credits](../../../worlds/beachroad/SOURCES.md)

## Description

**`world` library (`frontend/projects/world`, new)** — the boundary for Three.js, copied from
`main` (ADR 0030). It is imported only by dynamic `import()`, so neither Three.js nor the scene
enters the initial bundle. Adding it adds `ride → world` and `world → api` to the dependency rule
in `AGENTS.md` and to the ESLint boundaries in the same change.

- **`WorldRenderer`** (contract and `WORLD_RENDERER` token in `api`, `main`'s
  `world-renderer-port.ts`) — `start(canvas, world, nextFrame, segments)` resolves false when
  neither WebGPU nor WebGL 2 starts; `resize(width, height, pixelRatio)`, `draw(frame)`,
  `setFramePeriod(ms)`, `pauseBudget()` and `dispose()`. Telo Ride adds `backend`, the GPU API
  drawing the world, for the tag. `ThreeWorldRenderer` implements it with one `WebGPURenderer`,
  which takes a WebGPU adapter when the browser grants one and runs its own WebGL 2 backend
  otherwise (`forceWebGL` only for the performance sweep's test hook); it is the only type that
  names a Three.js type, and `dispose()` releases every GPU resource and the renderer
  (L2-065 AC1, AC2). The loader (`loadWorldRenderer`) imports it, and Three.js with it, on demand.
- **`WorldScene`** (block `world-scene`) — `main`'s canvas host: it loads the renderer after its
  view is in place, measures the display's frame period through `FrameScheduler` (the only
  `requestAnimationFrame` caller), starts the renderer, resizes it on a `ResizeObserver`, draws one
  frame per tick through `SceneDriver` while the race runs, and on destroy stops the loop,
  disconnects the observer, removes its listeners and disposes the renderer. It emits `started`
  with the backend, or `unavailable` once. Its canvas is hidden from assistive technology: the race
  scene around it is the one image.
- **`RenderQuality`** — `main`'s `render-quality.ts`, the pure table of four quality levels
  (ADR 0021): `techniquesAt(tier, backend, reducedMotion)` gives the techniques a level draws,
  those of its level and the levels below, the drawn look's only at `low`; with WebGL 2 it caps
  at `high`, so `ultra` is WebGPU only and a world asked for at `ultra` draws at `high`.
  `startTier()` opens the world at `low` on both backends (L2-065 AC4, AC5). The renderer reads
  the table and holds no rule about which level is in force.
- **`RaceWorldScene`** — `main`'s scene: the road, terrain, sky and props of the map's world,
  each world's scene module (`world-<id>.ts`) built on the shared kit and street table, with the
  panoramas of the worlds that have one served from the app's own origin
  (`projects/ride/public/worlds/<worldId>/`, ADR 0021). The road bends in the vertex stage (ADR
  0023). `SceneDriver` moves the camera along the route at the race's virtual speed each frame,
  and holds it while the race is paused. In a portrait viewport the camera keeps its vertical
  field of view and narrows its aspect, so the world fills the screen without stretching
  (L2-064 AC5).
- **`RiderFigures`** — the race's other riders in view, each one of `main`'s cyclist kit
  (`world-cyclist.ts`) in its jersey colour (`--jersey-<jersey>`), at its place on the route
  and on a line of its own across the road (`ridersOnRoad`); the ghost is the kit's rider in
  one translucent gold material, made with the scene so it compiles while the world loads
  (L2-064 AC3). The race hands the scene its field each second as `SceneFrame.riders`, metres
  from the rider; without them, as in a class, `main`'s simulated pacers ride instead.
- **`PhotorealTilesLayer`** — loads Google's photorealistic 3D Tiles for the map's real place
  through the Map Tiles API with the rider's key, and reports `refused` when Google rejects it.
  It is `3d-tiles-renderer` 0.5.4 (ADR 0021's amendment): a `TilesRenderer` with
  `GoogleCloudAuthPlugin` (the key on every request to `tile.googleapis.com` and nowhere else),
  `GLTFExtensionsPlugin` with Three.js's `DRACOLoader` (its decoder served from `/draco/`) and
  `ReorientationPlugin`, which puts the place's latitude and longitude at the scene's origin,
  up the scene's Y axis. The renderer imports the layer only on `stream`, adds its group to the
  scene, updates it with the camera each frame and disposes it with the scene. It reports
  `refused` when the root tileset fails or holds no root, and `streaming` with Google's
  attribution for the tiles in view each time it changes.

**Ride app**

- **`RaceWorld`** (`ride`, a directive in the race scene) — imports the `world` library when the
  race opens and creates its `WorldScene` in place, handing it the map's world, plan, the race
  clock, the virtual speed and whether the race runs. The scene goes with the race view when the
  rider leaves. `RaceStore` keeps `backend` for the tag and `worldUnavailable`, which removes the
  scene and leaves the map's photo. The race route binds `WORLD_RENDERER`.
- **Race scene** (block `race-scene` of the race page) — one image (`role="img"`) labelled with
  the map's world description ("The Old Town Criterium world: a cobbled old town under a blue sky,
  its cathedral spire on the horizon"). The map's photo (`race-scene__photo`) lies under the
  world's canvas and stays alone as the panorama when neither backend starts (L2-065 AC2).
- **Renderer tag** (element of `RaceBar`) — "WebGPU" or "WebGL 2", title "The GPU API drawing
  this world".
- **`RaceScenery`** (`components`, block `race-scenery`) — rendered only on a map with a real
  place while the world draws (not over the panorama, L2-066 AC9). It reads "Ride the real Bruges · Steenstraat to the Markt" and "Paste a Google Maps
  Platform key to stream it as photorealistic 3D Tiles. It stays on this device.", with a key
  field (placeholder "AIza…") and "Stream it", disabled while the field is empty. It emits
  `streamKey(key)`. Told `refused`, it marks the field invalid and reads "Google refused that key.
  The built-in world stays." (`role="alert"`); told `streaming`, it reads "Streaming the real
  Bruges · Steenstraat to the Markt" over Google's attribution (L2-066 AC4, AC7). From 640 px to
  1023 px no HUD panel covers it (L2-066 AC6).
- **`MapsKeyStore`** (`domain/storage`, the `MapsKey` contract and `MAPS_KEY` token in `api`, bound by the race route) — keeps the Maps
  key in this browser's localStorage only; the next race's panel holds it, and nothing streams
  until "Stream it" (L2-066 AC3, AC8). The key is never sent to Telo Ride's backend.
- **`MapDto.realPlace`** (`api`, served by the catalogue) — the real place's `name` ("Bruges"),
  `route` ("Steenstraat to the Markt"), `latitude` and `longitude`, or `null` for a map with no
  real place (L2-066 AC5). The race page hands it and the key to `RaceWorld`, which hands them
  to `WorldScene` and on to `WorldRenderer.stream(place, key, report)`.

The Content Security Policy that admits the Map Tiles API origin is designed by
security/restrict-third-parties.

### Caribana Parade

The catalogue must expose the historical GCN Training class *Intense Interval Blast*. The existing performance fixture instead copies another map and supplies a Caribana ID. Use the class’s 19 stages for the catalogue, setup, HUD and finish distance. Map Select opens the existing lazy world renderer. The Caribana branch loads the Ride One rider and cadence animation, with the existing chase camera, alternating bends and two rolling rises per 360 m. [Original rider and camera work](https://github.com/QuinntyneBrown/ride/pull/2060)

All tiers use the baked street in `worlds/caribana/caribana-tablet.glb`. The 24 m blocks draw up to 160 m ahead. Keep the skyline fixed and move the band at 0.6 m/s on the ride clock. Keep geometry and materials bounded and release them with the scene. Restore Low’s ink silhouette on Ride One using the standard outline pass (L2-065 AC4). Compute missing normals once when loading the unlit blocks.

#### Rider sightlines and feedback (#2487)

1. The interval panel pairs the active segment’s cadence aim with the resistance controller’s target. Keep the next stage and the separate bike readings. Allow for the two-row race bar on tablets. Fit the callout between the power and standings panels so Mute cannot intercept touches on the standings title.
2. Pass measured rpm through the lazy scene inputs to the driver for Caribana. Integrate revolutions over frame time, including zero rpm. Retain speed-based rotation without telemetry. Keep the rig’s baked joint poses, wheel travel and turn lean. Hold the pose for reduced motion.
3. Frame the chase view with clear space above the route profile. Paint short paired lane marks inside the barricades and ground the tyres with a soft contact patch. Keep the road centre clear. Compare Low at the opening, band and waterfront with the same HUD and distance.
4. Use the existing world music preference and player for the local parade track. Stop playback on pause, hide and teardown. Preserve the distinct ride sound setting.

| Rider view | Details to check | Reference |
| --- | --- | --- |
| Opening behind the band | Warm hard shadows, road paint, barricades, crowd scale and island flags | Real 01–04, 08–10, 15 and game 01–02 |
| Moving with the mas band | Feathered backpieces, King or Queen above the band, stilt walkers and steel orchestra | Real 05–07, 10–11 and game 03, 05 |
| Busy waterfront stretch | Layered crowds, tree cover and water, Gardiner spans, cream pavilion and stable CN Tower beyond the near band | Real 08–09, 12–14 and game 04–05 |

Use paired normal-HUD shots on a simulated bike. Count actual renderer submissions as well as animation callbacks over two moving samples on the production build, with the original benchmark’s viewport, CPU throttle and warm-up. The original 59.65 FPS callback measurement provides historical context. Compare the retained art against the [Caribana iteration record](../../../screenshots/caribana/README.md) and [source credits](../../../worlds/caribana/SOURCES.md).

#### Nano Banana artwork pilot (#2651)

1. **Pre-baked compressed textures only.** `tools/blender/caribana/pack_pilot.mjs` composites the checked-in Nano Banana source sheets (`tools/blender/caribana/pilot-sources/`) into the exact `Art_*`, `Mas_*` and `Asphalt_*` UV rectangles of `worlds/caribana/caribana-tablet.glb` (encoded with `EXT_texture_webp` for the alpha cutout atlas and clean spike-filtered dappled tree shadows on the 3-strip road texture) plus two 256 × 256 seamless rider detail maps (`riders/jersey-weave.webp`, `riders/bike-carbon.webp`). No runtime image-generation call exists.
2. **On-demand loading & disposal.** `world-caribana-tablet.ts` and `caribana-cyclists.ts` load the GLBs and rider textures only when the lazy world chunk starts; every texture, material and geometry is registered in `disposables` / `owned` and released on race exit. `ngsw-config.json` caches `/worlds/**`, `/riders/**` and `/maps/**` lazily so a loaded ride finishes offline when connectivity drops.
3. **Matching previews & legible telemetry.** `maps/caribana-parade.jpg` and `maps/caribana-parade-photo.jpg` are captured directly from the updated chase camera (`caribana-views.perf.ts`). Home, Map Select and Race HUD mocks (`docs/mocks/pages/home/caribana-pilot.html`, `docs/mocks/pages/map-select/caribana-pilot.html`, `docs/mocks/pages/race/caribana-*.html`) keep all controls, text and live cadence telemetry accessible in Angular and SVG over bright and shaded scenery. See the [art guide](../../../worlds/caribana/art-guide.md) and [pilot measurements](../../../screenshots/caribana-parade/2651.md).

### Central Park Loop

Keep the two equal horizontal cells on the existing crossed planes. Fit the complete crowns and trunk bases inside transparent gutters. Remove white sky within branches and at the border. Use the Caribana Nano Banana maple and elm sheet for the deciduous canopy. Pack the larger portraits into one lazy WebP within the previous 217,486 bytes. No changes to the skyline, vertex colours, draw distance or number of meshes.

The historical *15 Minute Cardio HIIT* supplies 16 stages and a 6.450 km finish. The catalogue currently omits the map. The concept street already provides a trotting carriage, joggers, a winged fountain and skyline, but its roadside objects recycle and towers travel with the camera. Map Select and setup must open a single physical Park Drive lap. Compress the park to the class length. The reservoir and Bethesda Fountain occupy separate bodies of water.

| Station | Rider-height target | Sources |
| --- | --- | --- |
| Southern carriage drive | Red and ivory hansoms beside painted lanes under mature trees. Driver, shafts, harness and spoked wheels read in profile. | Real 01–06, 12–13, 15 and games 01, 05 |
| Bethesda Terrace | Bronze wings above two bowls, brick paving, stair balustrades, nearby park furniture and the Lake behind. | Real 10–11 and games 02, 04 |
| Engineers’ Gate and reservoir | Runners, Citi Bikes and club cyclists pass the black fence and cinder path. The jet and tower reflections break a broad expanse of water. | Real 03, 05, 07–09, 14 and games 01, 03, 05 |
| West Drive and the southern finish | The two San Remo crowns and distinct slender Midtown towers pass behind autumn gold and green canopy in low pink light. | Real 01, 04, 06, 08–09, 12 and games 02, 04 |

Use the scene’s existing carriage proportions, trotting diagonal pairs and seeded runner speeds. The static Blender export owns terrace, fixed skyline, benches, painted lanes, rail and water reflections. Animated figures follow the physical centre line, advance on ride time, and release all meshes and materials on exit. Instance repeated figures and split static meshes into culled sections. Keep the camera at rider height. Compare identical HUD distances on the original street and the revised lap, then count submitted frames on the production tablet build. [Source credits](../../../worlds/centralpark/SOURCES.md)

### Cherry Blossom Festival, D.C.

The concept registers a blue spring sky and a pink haze around a generic street. Its historic class has 59 stages but no public map. Model five physical circuits of the basin in the class distance, using the same shore and fixed monuments each time. Store the original video, timings, cadence and target resistance with the course. Match the public map and rider HUD to that plan.

| Where to look | Rider-height details on Low | Sources |
| --- | --- | --- |
| Yoshino canopy | Low spreading dark limbs frame clusters of white and pale pink flowers. A narrow granite edge separates path and water. | Real 01–05, 11, 13–14 and games 01–02 |
| Jefferson and the water | White ring of Ionic columns, broad shallow dome and front steps on the opposite shore. Rippled reflections below the portico and trees. | Real 03–06, 14 and games 02, 04 |
| Mall lawns | Washington Monument’s tapered shaft and pyramidion extend above festival tents, banners, portrait photographers and families flying kites. | Real 01–02, 07–10, 12–13, 15 and games 03, 05 |
| Boat landing | Blue pedal boats carry passengers in front of the seawall and blossoms. Close visitors move against the fixed horizon. | Real 02–05, 11–14 and games 01, 04 |

Race Setup uses the existing segmented radio group for Daylight and Sunrise on a local ride. Carry the choice on that ride’s route into WorldScene and its renderer options. Store no account preference. The route, static mesh and moving actors are shared by both looks. Batch blossom clusters and visitors, bake distant reflections and animate bounded kite and boat groups on ride time. Compare normal-HUD views and observe real submitted frames on the simulated tablet. [Credited references](../../../worlds/cherryblossom/SOURCES.md)

### Champs-Élysées Finale

The concept street already draws the arc, Haussmann houses, plane trees, barriers, flags and spectators. The bounded street recycles past the rider and the public catalogue omits this class. Open the historical 27-stage sprint session through Race and model three compact laps between Place de la Concorde and Place Charles de Gaulle. Opposing carriageways share the same monument, wide pavement and city block positions throughout. The final gantry lies on the same line on each lap.

| View at rider height | Details to retain in Low | Sources |
| --- | --- | --- |
| Lower avenue | Granite setts, railings, shops and cafés beneath limestone balcony bands and slate mansards. Paired clipped plane rows keep the avenue axis open. | Real 01–06, 10, 13–14 and games 03, 05 |
| Charles de Gaulle turn | Large open main vault, secondary passage, relief panels, frieze, attic and projecting cornice. The bunch rounds the island. | Real 05–07, 10 and games 01–03 |
| Concorde return | Gold-tipped obelisk, bronze and gilt fountains, evening lamp silhouettes and Eiffel lattice crown beyond the Seine. | Real 08–09, 11–12, 15 and games 04–05 |
| Final sprint | Rows of moving tricolores, spectators, grandstands, distance boards and the gantry. The moving bunch broadens across the lane. | Real 01–04, 13–14 and games 01–02, 05 |

Bake surface wear and recesses into the shared street meshes. Use fixed skyline geometry and repeated spectator figures as in Caribana. Bound the moving cyclists and wind-driven cloth and animate both on ride time. Release their shared resources with the course. Photograph the original street and the physical route at equivalent HUD distances, then measure actual scene submissions on the production tablet build. [Credited reference folder](../../../worlds/champs/SOURCES.md)

### Chicago Loop Crit

The original Chicago concept supplies a sky and palette. Build one physical 1.75 km circuit shared by five laps of *20 Minute Crit Sprints*. Preserve the historical GCN video offset, target resistance and cadence for all 14 stages. Use eased quarter-circle kerbs at the square corners and fixed coordinates for both river crossings and every building.

| Location | Details at rider height | Reference material |
| --- | --- | --- |
| Wabash straight and CTA station | Green and weathered ochre I-columns, riveted gussets, paired girders, closely spaced ties and platform stairs. The moving silver train has dark windows, doors, couplings and bogies. Repeated track shadows break across the road. | Real 01–07 and games 01–02 |
| North river crossings | Span hinges, red-brown side trusses and grating over green water. Marina City has paired cylindrical concrete balcony stacks. The Sears/Willis silhouette and antennae remain fixed behind masonry and glass blocks. | Real 03–05, 10, 14 and games 02, 04 |
| State Street return | Chicago Theatre vertical letters and marquee, older stone window bays, modern reflective towers and stoplights. Barrier feet, spectators and sponsor banners delineate corner entry. | Real 07–13, 15 and games 01, 03, 05 |
| Roadside detail | Tyre-worn crosswalks, utility covers, patched pavement, yellow cabs and newspaper boxes. A shared steam sprite rises above selected grates and holds on pause. | Real 01–03, 06–12, 15 and games 01, 04–05 |

Build and batch static geometry in Blender. Animate short train consists and steam on ride time. Synthesize the rail rumble locally with a bounded audio graph, gated by distance, pause, and the rider’s sound preference. Dispose it when the race closes. Ride from the normal map catalogue to record paired shots and moving submitted-frame samples. [Credited sources](../../../worlds/chicago/SOURCES.md)

### Chichén Itzá

The existing class world repeats a 400 m causeway and paints the nine-terrace pyramid in its horizon. Earlier rider evidence records a uniform canopy and hidden lower terraces, then a fix to keep the pyramid upright on bends. Preserve the raised road, textile patterns, visiting families and flying parrots. Give the cenote, temples and plaza separate, fixed places on the 12.7 km route. Preserve *The Full Pyramid*’s 21 stages and its original video.

| Section | What the rider sees | Source references |
| --- | --- | --- |
| Sacbé and shade | Dusty pale road, rubble shoulders, slender trunks and ceiba buttresses at different distances. Hand-painted textiles and visitors stand outside the racing line. | Real 01, 03, 05, 08 and games 01–03 |
| Cenote rim | Irregular sheer walls with recessed bands, hanging roots, reflected foliage and still green water below the road. The rim curves long enough to reveal the depth. | Real 03, 08, 13 and games 03–04 |
| Temple approach | Long staggered rows of stone columns, individual drum seams, terraced Warriors temple with carved uprights, serpent heads and low weathered relief platforms. | Real 04, 09–12, 14–15 and games 01, 05 |
| Plaza finish | Four stairs climb nine stepped terraces to the summit temple. Grey limestone stands in harsh overhead light over grass and pale bare ground beneath towering cumulus. Visitors give the monument scale. | Real 02, 06–07, 09, 14 and games 02, 04–05 |

Use physical centre-line positions for the camera, grade, surfaces and actors. Batch forest cutouts in sections; keep the temples separate from near-road culling. Animate the bounded group of parrots, moving visitors and cloud drift on ride time. Compare normal race entry on the simulated bike with the [earlier scene](../../../screenshots/chichen/README.md) and the [credited sources](../../../worlds/chichen/SOURCES.md).

### Cinque Terre · motion on the SP370

Keep the existing Blender-built corniche, the original 20 class stages and the five village sites. Earlier course passes built the terraced vineyards, capstones, boats on chocks, Doria tower, cafés, balconies, shutters, fishermen’s nets, churches and trail crossings. They also corrected the moving horizon and made the castle visible from the road. Build on those assets. The fishing boats offshore and walkers at the crossings currently stand in baked geometry.

| Sightline | Treatment from the saddle | Credited references |
| --- | --- | --- |
| Corniche and terraced hills | Retain capstones, grade, vines, scrub, olives, agaves and the stone stair. Make walkers with packs and separate trekking poles advance at human pace where the path meets the road. | Real 01–03, 11, 14–15 and games 01, 03, 05 |
| Vernazza | Keep Santa Margherita and the Doria tower fixed over the harbour. Moor original double-ended painted gozzi with a dark gunwale, benches and oars. Animate rocking and nearby broken foam together on ride time. | Real 07–09, 14 and games 02, 04 |
| Manarola, Corniglia and Riomaggiore | Preserve each village’s original geometry. Dark green shutters, terracotta coping and warm façade colours stand against deeper blue-green sea and cooler headlands. The afternoon light warms approaching the finish. | Real 01, 04–06, 09–13 and games 01, 03, 05 |

Determine boat and path positions from the authored centre line; keep the original fixed boats on their chocks. Use bounded shared geometry and materials for walkers, boats and surf. Sample actual submitted frames and capture the existing and revised race at the same chainages. [Earlier course views](../../../screenshots/cinqueterre/README.md) and [reference credits](../../../worlds/cinqueterre/SOURCES.md).

### Cliffside Coast · Headland Road

The catalogue exposes `cliffside-coast` after the Prairie Paceline bot-race unlock. Race Setup passes world `coast` to the course renderer. The existing Blender course already has guardrails, cottages, scattered pines, an offshore rock field and a banded lighthouse. The long folded road doubles back across the same land. The shoreline loses its place on the right, yellow gorse reads as isolated lumps and there are no moving breakers or occupied overlooks.

| From the saddle | Geometry, material and movement | References |
| --- | --- | --- |
| Opening and first surge | Follow the contour with a succession of coves on the right. Keep the stage distances and existing centre-line heights. Model layers of weathered pale cliff over a darker tidal band, with turf overhanging the top. The sun stands low over the sea ahead and to the right. | Real 01–07 and 13, games 01, 02 and 04 |
| Lookout and lantern | Build out the lay-by beyond the running lane with stone coping, a parked car, walkers and a path to the viewpoint. Keep a single tapered white tower on its promontory with windows, a gallery, glazed lantern, roof and finial. | Real 11, 12, 14 and 15, games 02 and 03 |
| Coves and lower headlands | Break foam into separate lines that advance and fade where the water reaches the rocks. Keep the distant surf broad and the closest wash finer. Baked silhouettes and material variation define the windward grass, gorse flowers and heather. | Real 05–10 and 13–15, games 03–05 |

Use Caribana’s separation of near surface detail and fixed skyline. Batch the cliff strata and plants into native course sections. Derive the moving surf and lookout positions from the built coast and animate them on ride time. The world owns and disposes the shared actor meshes. Keep both graphics backends and the existing fallback. Compare matched opening, crest, cove, lookout and lighthouse views through the simulated race. Measure two one-minute runs on Low at 4× CPU throttle. [Visual references](../../../worlds/coast/SOURCES.md).

### Lake Como · the shore road

The original Como class scene built villas, launches, ferries, Bellagio’s point and a wooded far shore. Earlier rider feedback fixed the mountains sliding sideways in bends. The race catalogue lacks a Lake Como entry. Restore the original Seated Surges plan and route `lake-como` through Race Setup to the lazy course renderer and `courses/como` assets (ADR 0034 and ADR 0035). Keep the far shore fixed. The western shore and Bellagio and Varenna sightlines compress real distances into the workout.

| View from the saddle | Construction and motion | References |
| --- | --- | --- |
| Shore and villages | Set a downhill lake edge behind a narrow coping or iron rail. Vary the pastel buildings, shutters and roofs with site-specific church towers. Keep water close to the road through the bends. | Real 01–06, 11–14 and games 01, 04, 05 |
| Villas and galleries | Villa Carlotta stands behind linked garden terraces. Balbianello has two slim towers, a loggia and a rocky wooded point. Give the short gallery actual openings at both ends. Plane crowns and cypresses frame the sightlines. | Real 07–09, 11, 14–15 and games 01–03 |
| Open lake | Use fixed, increasingly pale mountain layers for depth and share materials across landings and vessels. A white two-deck ferry and low hydrofoil follow separate crossings with wakes driven by ride time. | Real 02–04, 06, 09–10, 12–13 and games 02–05 |

Caribana’s foreground, middle distance and fixed skyline inform the rail, moving boats and mountains. Match HUD-visible views to the same chainages before and after. Test pause and resume through Map Select and measure actual Low/WebGL 2 submissions through the promenade and the ferry crossing on the simulated tablet. [Reference credits](../../../worlds/como/SOURCES.md).

### Comuna 13 · the escalator streets

The older class maps `comuna13` to a midday palette and a bending road. It has no dedicated race catalogue entry. Race Setup must pass the restored class stages to the existing engine, with the Blender-built course loaded through the lazy world renderer. Keep the bike on sloping concrete beside the stair and escalator flights. Compress the neighbourhood into a succession of switchback blocks, increasing the rise in the harder stages.

| Section | Construction and movement | Reference IDs |
| --- | --- | --- |
| Entrance and painted lanes | Hang pennants between houses. Place original local-scale portraits, birds and flowers on masonry; bake pigment wear and mortar lines. Reuse the texture across distinct wall panels, leaving clear sightlines through the bends. | Real 03–05, 07, 09, 11, 12, 14; games 01–03 |
| Escalator flights | Place shallow-pitched orange roofs on thin posts and rise from a real lower landing to an upper one. Move riders with the treads. The road and painted stairs keep separate paths. | Real 01, 02, 06, 07, 15; games 02, 04 |
| Dance terrace and market | Dancers alternate a crouch, a turn and floorwork. Place a watching group beyond the riding line and fruit, griddle and crafts beneath awnings. Use bounded repeated figures and cover the closest faces with artwork at rider scale. | Real 02–05, 08–10; games 01, 02, 05 |
| Upper hillside | Layer brick homes, sheet-metal roof ribs, rebar, tropical plants, distant city towers and the opposite mountain ridge. Keep the panorama in world coordinates. | Real 06, 08, 13–15; games 03–05 |

As on Caribana, foreground actors move against a separately drawn fixed skyline. Hold motion on the race clock. Use shared meshes for repeating people and release textures and buffers on exit. Measure submitted world frames in two one-minute Low/WebGL 2 samples and match each HUD screenshot to the existing class view at the same distance. [Reference credits](../../../worlds/comuna13/SOURCES.md).

### Coney Island Boardwalk

The course keeps the original boardwalk from [rider feedback #926](https://github.com/QuinntyneBrown/ride/issues/926). The physical course supplies distance and elevation. Its scene reuses the existing ConeyStreet plank texture, ribbons, chalk, beach furniture, façades and ride structures. A single owner releases the street geometries, textures and materials on race exit. The ride clock supplies the wheel angle and train position so a pause holds their pose. The landmarks keep their positions along the boardwalk as the rider passes.

| View | Detail at riding speed | References |
| --- | --- | --- |
| Planks and promenade | Keep the timber colour variation, nail heads and herringbone scale. Green railings separate the walkway from the Atlantic. | Real 01–03, 06–07 and 14, games 01 and 03 |
| Clam bars | Ruby’s and Paul’s Daughter carry individual lettered fascias, service windows, counters, awnings and bunting. | Real 03–05, games 01 and 04 |
| Wonder Wheel | Fixed gondolas stay outside the paired rims. The inner gondolas run on curved tracks and remain upright. | Real 08–09, games 02 and 05 |
| Cyclone and Thunderbolt | The Cyclone train follows its timber-supported track. The Thunderbolt’s steel lift and orange track give the two rides distinct silhouettes. | Real 04, 10–11 and 15, games 02 and 04 |
| Beach and horizon | Beachgoers, towels and umbrellas sit in front of the surf. The pier piles lead toward open water and the red tower rises above the sand. | Real 06–07 and 12–14, games 03 and 05 |

### Copacabana Promenade

The red ciclovia follows the bay from the fort towards Leme. Its course takes distance, target resistance and cadence from the original GCN Training Quick Sprint Session. A fixed landmark group carries the granite domes behind the curved shore. The foreground follows Caribana’s separation of nearby activity from its skyline. Limited groups of figures and breakers advance on the ride clock and release their shared buffers when the rider leaves.

| View | Construction and sightline | References |
| --- | --- | --- |
| Posto 6 and quiosques | Lay Portuguese-stone wave bands in metres alongside the red cycle lane. Build round kiosks with serving windows, canvas shades and yellow chairs. | Real 01–04, games 01–02 |
| Beach courts | Tensioned nets and posts stand perpendicular to the water. Players shift their weight and reach to receive the ball through a repeating rally. | Real 05 and 08–09, games 02 and 04 |
| Avenida Atlântica | Coconut trunks lean toward the water. Broad tropical almond crowns shade the avenue and kiosk tables. Crossings and kerbs separate the cycle lane from traffic. | Real 01–03, 09–10 and 13–14, games 01 and 03 |
| Copacabana Palace | The white central pavilion, projecting wings, upper cornice, balconies and arched windows interrupt the apartment façades. | Real 09–11 and 14, games 01 and 03 |
| Leme and Sugarloaf | Pão de Açúcar has a steep granite face above a green base. Nearer headlands overlap it differently round the bay. | Real 05–07, 12 and 15, games 04–05 |
| Atlantic | Repeated shallow waves fold into strips of foam. Warm sunset reflections stretch toward the beach, opposite the apartment shadows. | Real 05–07, 09, 13–15, games 04–05 |

### Copenhagen Cycle Superhighway

The race follows a condensed Supercykelsti from the commuter avenues to the harbour. The physical route uses the original class stages. Caribana’s fixed skyline and moving parade inform the separation between copper spires, waterfront façades and near-field riders. Repeated bicycle wheels and frames share geometry. The race clock drives pedals, traffic lights and speed markers, including pause and resume.

| View | Construction and riding sightline | References |
| --- | --- | --- |
| Protected track | Granite kerb, blue crossing paint, asphalt wear, orange C signs, counter display, public pump and low footrest. Signals face the bike lane. | Real 01–02, 06–07 and 13–14, games 01 and 03 |
| Commuter rush | High handlebars, coat silhouettes, mudguards and baskets identify upright city bikes. A two-wheeled long-john and three-wheeled front-box cycle have distinct frames, boxes and wheelbases. | Real 01–02 and 06, games 01 and 03–05 |
| Cykelslangen | The orange running surface rises into an S bend above the water on slender piers with closely spaced rail pickets. | Real 03–05 and 12, games 02 and 04 |
| Harbour baths | Timber decks and stairs enclose blue water with swimmers, a lookout and a striped red-and-white marker. | Real 10–11 and 15, games 02 and 05 |
| Nyhavn | Narrow gables, uneven roof heights, windows and awnings rise across a row of wooden vessels. Trees and crowded racks stand in the foreground. | Real 08–09 and 15, games 02 and 03 |
| Inner harbour bridge | Distinct bridge rails and spans open views towards the distant quays and copper spires in low northern light. | Real 05, 11–12 and 15, games 02 and 04 |

### Cornish Harbour

The same 2.4 km circuit returns to the harbour for three passes during Nasty Pasty Sprint Session. The route draws on Padstow, Mousehole, St Ives and Polperro. Its slate sky and wet grey lanes preserve the earlier minimalist direction. Detail is concentrated where the rider can recognise it, with open water and uncluttered approaches between the quay, shops and headland. The fixed lighthouse and receding cottages use Caribana’s separation of foreground activity from a fixed skyline. [Rider feedback #932](https://github.com/QuinntyneBrown/ride/issues/932)

| View | Construction and riding sightline | References |
| --- | --- | --- |
| Lane and climb | Pale walls, slate roof pitches, chimneys, granite kerbs and one parked vehicle follow the slope. | Real 03, 06–07, 10, 14–15, games 01 and 03 |
| Harbour boats | Blue, red and off-white fishing hulls carry small wheelhouses, rails and working gear. Boats in deep water bob, grounded boats heel on the sand. | Real 01, 04–05 and 08–11, games 02 and 05 |
| Quay wall | Dark wet lower courses line pale granite coping, iron ladders, bollards and coiled pots. Fishermen and a dog share the quay path. | Real 01–02, 04–05 and 09, games 01 and 04 |
| Shop corner | The pasty shop has a painted fascia and display window, a chalkboard and a hanging basket. Visitors gather in small groups. | Real 03, 06–07 and 13–15, games 01 and 03 |
| Harbour mouth | A lighthouse ends the stone arm. Gulls with dark wingtips pass the green headland. Low light glints on water, wet sand and stone under a broken cloud layer. | Real 08–12, games 02, 04 and 05 |

## Requirements

The feature realizes the following level-2 (L2) requirements. Each L2 requirement refines a
level-1 (L1) requirement, cited by identifier.

| L2 ID | Refines (L1) | Requirement |
|-------|--------------|-------------|
| `L2-064` | `L1-012` | During a race the map's 3D world shall be drawn from the rider's place on the route, with the camera moving forward at the rider's virtual speed, computed by a documented power-to-speed model whose constants are an open question. Other riders within view shall be drawn in their jersey colours at their places on the route, the ghost translucent gold. Assistive technology shall read the world as one image with a description ("The Old Town Criterium world: a cobbled old town under a blue sky, its cathedral spire on the horizon"). In a portrait viewport the world shall be reframed to fill the screen without stretching. |
| `L2-065` | `L1-012` | With WebGPU the world shall be drawn with WebGPU and the tag shall read "WebGPU"; otherwise with WebGL 2 and the tag "WebGL 2". The tag's title shall be "The GPU API drawing this world". With neither, the world shall be replaced by the map's panorama and the race shall still run. While the tab is hidden the world shall stop drawing and the race clock and telemetry shall carry on (L2-133). |
| `L2-066` | `L1-012` | On Old Town Criterium the scenery panel shall read "Ride the real Bruges · Steenstraat to the Markt" and "Paste a Google Maps Platform key to stream it as photorealistic 3D Tiles. It stays on this device.", with a key field (placeholder "AIza…") and "Stream it", disabled while the field is empty. An entered key shall be stored only in this browser and sent only to Google's Map Tiles API, never to Telo Ride's backend. When Google refuses the key, the built-in world shall stay and the panel shall read "Google refused that key. The built-in world stays." with the field marked invalid. A map with no real place, or a race on its panorama, shall have no scenery panel. From 640 to 1023 px no HUD panel shall cover the panel. While the tiles stream the panel shall read "Streaming the real Bruges · Steenstraat to the Markt" with Google's attribution. A stored key shall fill the field on a later race, and nothing shall stream until "Stream it". |

## Diagrams

### System context

Telo Ride draws the world itself. Google Maps Platform takes part only when the rider streams
real-world scenery with their own key.

![C4 system context for rendering the race world](diagrams/c4-context.png)

### Containers

The Ride app loads world assets from its own origin, keeps the Maps key in browser storage, and
calls Google's Map Tiles API directly. The Telo Ride API takes no part in drawing.

![C4 container view for rendering the race world](diagrams/c4-container.png)

### Components

`RaceWorld` imports the lazy `world` library and creates `WorldScene`, which loads and drives
`WorldRenderer`; the renderer chooses its backend and composes the quality table, scene, rider
figures and the optional tiles layer.

![C4 component view for rendering the race world](diagrams/c4-component.png)

### Class structure

`ThreeWorldRenderer` owns the scene, the figures and the tiles layer and disposes them together.
`WorldScene` holds the renderer; `RaceStore` keeps the backend it reports.

![Class diagram for rendering the race world](diagrams/class-structure.png)

### Behaviour — start, draw and dispose the world

`RaceWorld` loads the chunk, and `WorldScene` starts the renderer, which draws with WebGPU or
WebGL 2 or reports that neither starts, leaving the panorama. No frame is drawn while the tab is
hidden, and leaving the race disposes every resource.

![Sequence diagram for starting, drawing and disposing the world](diagrams/sequence-start-draw-and-dispose.png)

### Behaviour — stream real-world scenery

The key goes to browser storage and to Google's Map Tiles API only. A refused key leaves the
built-in world in place and the panel says so.

![Sequence diagram for streaming real-world scenery](diagrams/sequence-stream-real-scenery.png)

## Open questions

- **Slice 8.1 follows `main`'s rendering (ADR 0030).** This design first named a separate
  `RendererBackendProbe`, `start(canvas, map, quality)`, `setVisible` and a `RaceWorldStore` with a
  `RaceScene` component. `main` has none of them: `WebGPURenderer` chooses its backend itself, the
  canvas host is `main`'s `WorldScene` with `FrameScheduler`, and the hidden tab is handled by the
  scheduler requesting no frame. The design now describes `main`'s shape; `main` wins on rendering.
- **The renderer arrives in two slices.** Slice 8.1 carries `main`'s `world-renderer.ts` as far as
  starting, sizing, the frame budget and disposing; slice 8.2 brings the rest of the file, which
  builds and draws the scene, so the canvas stays clear over the map's photo until then.
- **Slice 8.2 draws `main`'s scene as it is.** The camera keeps `main`'s fixed vertical field of
  view in a portrait viewport rather than widening it, which still fills the screen without
  stretching. `main`'s scene reads each segment's start second, which `WorldScene` adds to the
  plan's segments (`timedSegments`). Until slice 8.3 places the race's own riders, the scene
  draws `main`'s six simulated pacers around the rider, as `main` does.
- **Slice 8.3 draws the riders with `main`'s cyclist kit.** This design first named one
  instanced mesh for the riders; `main` draws each rider as a group of the kit's shared
  geometries, and `main` wins on rendering, so a race rider is one of those groups, made the
  first time it rides into view and dressed for the tier (toon twins and warmer ink at low, the
  road's bend). The rider wears the race board's You jersey (`--jersey-you`) rather than
  `main`'s `--color-rider-4`, which Telo Ride's tokens do not have. The race's field moves once
  a second, as the standings do, so a rider's gap changes in whole-second steps.
- **Slice 8.4: the world opens at Low.** `main` opens World Ride at `low`, the drawn look, on
  both backends and never raises the level during a ride (its L2-111 AC3, amended on
  2026-11-21: opening at `ultra` or `high` lowered the tier while the rider watched). `main`
  wins on rendering, so L2-065 AC5 says the same, and L2-159's Auto, L2-152's examples and the
  Settings and World loading mocks follow: Auto starts at Low, or at the level the device check
  found. A chosen level (slice 20.2) and the device check (20.3) are how a rider sees the levels
  above; until then only `main`'s test-only probe pins one.
- **Slice 8.6: a hidden tab draws nothing at all.** `main`'s frame scheduler stops requesting
  frames while the tab is hidden, but `WorldScene` also draws one frame whenever an input
  changes, and the race clock's second is an input, so `main` drew a frame each second in a
  hidden tab. The smallest change to the copied code: `WorldScene` keeps a `visible` signal from
  `visibilitychange`, and its input-driven frame waits for it (L2-065 AC3). The panorama
  (L2-065 AC2) has stood since slice 8.1.
- **Slice 8.7: real-world scenery is built new on `main`'s renderer.** `main` has no 3D Tiles,
  so the tiles layer is new, in `main`'s style, and changes no copied scene: the built-in world
  stays drawn and the tiles join it around the place's origin. Lining the tiles' streets up with
  the built-in road (and hiding the built-in buildings they overlap) is left open. The design
  first named `SettingsStore` and a `RaceWorldStore`; the key has its own `MapsKeyStore` until
  Settings (journey 20) gathers the stored settings, and the race page holds the panel's state.
  A tile's embedded textures and the Draco decoder's worker need `blob:` and
  `'wasm-unsafe-eval'` in the Content Security Policy (L2-131 AC1).
- **Vice City has no world on `main`.** Its race draws South Beach Sunrise, whose terrain its
  catalogue entry already takes (slice 7.3), until a Vice City world is built.

## Bealach na Bà (#2080)

Model the road as a single continuous ribbon shared by rider physics, mesh and elevation readout. Begin beside Loch Kishorn and widen one verge into signed passing places. Near the headwall, measure grade against horizontal distance and ease the steering into reversing switchbacks. Keep the warning panel, cattle-grid bars and wall capstones in the foreground. The pen floats and mooring cages belong to the loch in world coordinates. Separate the headwall from the farther island ridges so both retain their position as a rider turns.

| Rider view | Real references | Game references | Low-tier treatment |
| --- | --- | --- | --- |
| Foot and lower moor | 05, 08, 11, 15 | 01, 03 | Original warning lettering, broken tarmac, grazed verge and blue passing-place plates. Batch the drystone walls, fences and grid rails. |
| Loch Kishorn | 04, 07, 09, 14 | 02 | Dark water, circular cage rims and anchored barges. Retain a clear sightline from the turning road. |
| Corrie headwall | 01, 02, 03, 10 | 03, 04 | Expose the grade on the narrow switchbacks. Merge layered sandstone, talus, heather and bracken into distance sections. |
| Summit and Inner Sound | 12, 13, 14 | 02, 05 | Keep Raasay low in front of the sharper Cuillin. Drift low cloud and light through the corrie on ride time. |

The workout selects the archived stage sequence. The profile panel samples course geometry. Update approaching sheep, distant deer and bounded drizzle with the same elapsed time, and release their scene resources on exit. Measure the lower road and upper hairpins with the simulated bike in headed Chromium on Low/WebGL 2. [Reference credits](../../../worlds/bealach/SOURCES.md)

## Big Sur (#2081)

Lay the road around both mouths of Bixby Canyon so the rider approaching on the northern slope can see the outer bridge face. Keep the deck level across the gorge, and build the arch under the same metre-indexed centre line. Rocky Creek has a shorter arch, more closely spaced piers and a tree-framed approach. The coastal bends use worn double yellow lines and low rails interrupted at gravel turnouts. The inland slope changes from golden grass and chaparral to darker redwood crowns. Only the course's original geometry and textures ship.

| View from the road | Real references | Game references | Implementation |
| --- | --- | --- | --- |
| Bixby Creek Bridge | 05, 06 and 10 | 03 and 04 | Construct the pale concrete arch ribs, spandrel columns and parapet slots separately. Cast dark baked shading under the deck and keep both anchorages visible over the canyon. |
| Highway 1 and Rocky Creek | 01–04, 07, 08 and 11 | 01 and 05 | Carve the two lanes into the hillside, with short passing turnouts, low scrub, cypress silhouettes and a redwood-filled creek valley. |
| McWay Cove and Pacific | 09 and 13–15 | 02 and 04 | Recess the pocket beach into a headland. Drop fresh water from the cliff to sand, with spray below. Offshore breakers wrap around dark stacks at different phases. |
| Marine layer | 10–12 | 02 and 05 | Drift a few translucent banks across the hills on ride time. Keep the nearest edge line and both bridge decks visible under low detail. |

Use the physical rider distance for the HUD and the grade. Bake static detail into shared route chunks, draw moving spray in bounded batches, and release geometry and materials on leaving the course. Preserve the archived GCN stage sequence. Compare six rider views to the baseline and time two moving one-minute samples in headed Chromium. [Credited references](../../../worlds/bigsur/SOURCES.md)

## Blackpool Illuminations (#2082)

The existing scene establishes the switch-on, coloured arches, trams and the illuminated tower. Bring those details to the full 5.63 km course and place the rails on the seaward side of the road as in the reference photos. Give the Tower a fixed lattice silhouette above the arcade roofs. The geometry and catalogue share one course centre line. Keep shop signs, wet rails and the ends of piers readable across all nine stages.

| Location | Real photographs | Game views | Low-tier construction |
| --- | --- | --- | --- |
| Tower and Comedy Carpet | 01, 02, 06, 09–11, 14 | 01, 04 | Four tapering lattice legs support galleries, a lit crown and flagstaff. The foreshore has original embedded lettering and a cluster of spectators. |
| Golden Mile, Central Pier | 01, 05, 08, 12, 13 | 02, 05 | Bays of lit arcade and chip-shop windows, stepped seawall, Victorian piles and the Central Pier wheel separate the three planes of the view. |
| Heritage and Flexity trams | 03, 04, 07, 08, 15 | 03 | Different body lengths, liveries, lit upper saloon and articulation. A continuous dwell-and-depart cycle follows the rails, with bounded moving batches on the ride clock. |
| North Pier and Gynn Square | 02, 05, 06, 12 | 02, 04, 05 | Grade the sky from autumn blue to charcoal. Individual festoon bulbs, shaped illuminated figures and their wet-surface reflections lead towards the pier lights and northern displays. |

Load the course assets when the race is entered. Bake repeated frontage, railings, lights and spectators into shared material groups. Reserve runtime motion for trams, the wheel and the illumination sequence, and dispose of scene resources on exit. Measure at the Golden Mile and Tower through the simulated bike with the same tablet settings used for Caribana. [Credited references](../../../worlds/blackpool/SOURCES.md)

## Blue Mountains, Jamaica (#2083)

The baseline race has the rider, HUD, resistance and cadence but no place-specific course in the map catalogue. Restore the archived stage sequence in the catalogue. Load the authored model at race entry through the course renderer. Its physical centre line supplies the stage distances, reversing bends and physical elevation. Follow L2-064–066 and L2-159–160 for the rider view, local scene and submitted-frame budget.

| Rider viewpoint | Real references | Game references | Low-tier treatment |
| --- | --- | --- | --- |
| Mavis Bank coffee works and planted terraces | 04, 06–08, 12, 13 | 01 and 02 | Tin sheds, gate, coffee drying beds and actually stepped soil. Merge coffee crowns, bright leaf highlights and clusters of red cherries into nearby groups. |
| Sound-system yards | 10, 14, 15 | 02 and 04 | Original speaker cabinets, recessed cones, painted shutters and open shop counters. Drive the cones and people beside the decks from elapsed ride time. Follow the rider’s sound settings for any audible cue. |
| Switchbacks and Hagley Gap | 04, 05, 09, 12, 13 | 01, 03, 05 | Alternate the direction of travel on real turns. Cut local gullies and broken shoulders into the lane. Place a church and village homes behind banana stands and tree ferns. |
| Blue Mountain Peak and lower Yallahs valley | 01–03, 05–08, 11 | 03, 04, 05 | Fix the layered ridges and low Kingston silhouette in world coordinates. Move soft mist across nearby tree trunks, with gaps that reveal slope and distance. |

The race condenses several villages into one workout. Use low-cost silhouettes for distant neighbourhoods and keep individual cherries and speaker detail close to the road. Compare matched rider views to the generic race and measure two moving 60-second tablet samples. Release every scene allocation on exit. [Credited references](../../../worlds/bluemountains/SOURCES.md)

## Blue Ridge Parkway (#2084)

The historical world preset supplies autumn light. The current map catalogue and list of Blender courses omit this ride. Restore the 13-stage class and enter through Map Select, Race Setup and Race. The course renderer loads `courses/blueridge.course.json` and `courses/blueridge.glb` on either graphics backend. Use physical road distance for the scene, standings and profile. The 24.25 km workout condenses locations along the Parkway into a single ride.

| Rider view | Real photos | Game views | Geometry and light |
| --- | --- | --- | --- |
| Meadows and the canopy on the two-lane approach | 01, 04, 07–09 | 01–03 | Hardwoods overhang the bends. Give maples irregular red crowns, hickories gold leaflets, oaks deeper orange and mountain laurel a low evergreen silhouette. Use split-rail fences on open farmland. |
| Memphis Ridge and Grandview overlooks | 05, 10–12, 14 | 02, 04 | A paved pull-off has a low wall of individually coloured fieldstones and a named timber sign. Cooler fixed ridgelines overlap into the distance. Thin banks of morning fog drift below the road. |
| Linn Cove, the stone arch and the rock tunnel | 02, 03, 06, 15 | 04, 05 | Expose the curved segmented concrete deck, tapered piers and open gap below from the preceding bend. Model the masonry arch and dark tunnel bore separately, using inset joints and road-aligned abutments. |
| Mabry Mill | 09, 13, 14 | 01, 03 | Timber siding, pitched metal roofs, pond and the open wooden wheel form one silhouette. Turn the paddles on ride time, with a soft reflection under the far bank. |

Follow ADRs 0021, 0023, 0030, 0034 and 0035. Keep the skyline fixed like Caribana’s Toronto skyline. Merge static colour and wear into the local meshes and bound the dynamic fog and wheel geometry. Stop animation when paused and dispose of scene-owned assets when the rider exits. Capture rider-height views with the HUD before and after. Run two moving 60-second low/WebGL2 samples with fourfold CPU throttling and record submitted frames and draws. The restored photos and game images stay in the reference folder. [Credits](../../../worlds/blueridge/SOURCES.md)

## Bondi to Bronte (#2085)

The old Bondi preset provides daylight and a rider. Map Select currently lacks the class and the renderer lacks an authored coastal course. Restore the archived workout and draw `courses/bondi.glb` using `courses/bondi.course.json` for the centre line, timed stages and camera. The 6.15 km course brings the cemetery overlook into a headland loop before returning to finish alongside Bronte Baths.

| Rider view | Real references | Game references | Scene on the tablet |
| --- | --- | --- | --- |
| Promenade and Icebergs | 01–03, 11–13 | 01, 02 | Curve the beach and shoreline around Bondi Bay. Set the big lap pool and smaller pool inside white seawalls, retain lane marks below the water, and step the club building up the headland. Show surfers outside the swimming area. |
| Sandstone, Tamarama and its surf club | 04, 09, 15 | 01, 03, 04 | Shape exposed sandstone beds, dark recesses and rounded shelves. Break swell against the shelf toe, with surfers farther out. Keep the ochre surf club and its blue lettering in the small cove. |
| Waverley boardwalk | 05 and 06 | 03–05 | Timber decking and a seaward metal rail round the cliffs below stepped rows of white headstones. Stairs connect pedestrian landings without breaking the rider’s centre line. Walkers and runners keep to the verge. |
| Bronte beach and baths | 07, 08, 10 and 14 | 02, 04, 05 | A distinct beach and park precede the rock bath at the southern end. Norfolk pine tiers and coastal scrub identify the skyline. Use a hard sun, blue water and sunlit trim on wave crests. |

Apply the fixed depth layers, baked wear and shared moving geometry used by Caribana. The ride clock drives whitewater, surfers and path users. Merge static landmarks into cullable route sections. Dispose of scene geometry, textures and moving buffers on exit. Measure the 4× CPU low/WebGL2 ride at the pools and Waverley boardwalk after the warm-up, including submitted frames. Preserve both graphics backends under ADRs 0021, 0023, 0030, 0034 and 0035. [Credited references](../../../worlds/bondi/SOURCES.md)

## Bonneville Salt Flats (#2086)

Rider feedback specifically praises the original World Ride road. Keep its seeded packed-salt texture, dark parallel tyre scoring, narrow black guide line, open white shoulders, flags, crew colours and mountain horizon. The original `BonnevilleStreet` assembles the pits, timing equipment and a moving streamliner on a short recycling street. Race currently has no authored catalogue course for the 20-stage class. Load an 8.25 km level course with physical mile markers through Map Select and Race Setup. Share the existing road texture with the lazy course renderer. [Rider feedback #918](https://github.com/QuinntyneBrown/ride/issues/918)

| View from the saddle | Real references | Game views | Treatment |
| --- | --- | --- | --- |
| Start and the black line | 01–05, 12 and 15 | 01, 03 | Broad pale flats, a packed strip with tyre scoring, one black line and a timing gantry. Local polygonal crust and windblown ridges give way to a continuous white silhouette. |
| Speed Week staging | 06–11 | 02, 04, 05 | Vary motorhome bodies, enclosed haulers, canopies and team markings. Give streamliners long tapered noses and tiny cockpits, hot rods exposed wheels, and the push truck a low bumper. Animate the staged vehicle and crew together. |
| Mile boards and the Silver Island Mountains | 01, 04, 05, 12–15 | 01 and 03 | Number boards at actual miles. Fix the low irregular range to the northwest. Place an inverted silhouette and a moving shimmer beneath it; use the photos of wet salt for the far reflection. |
| I-80 and the viewing area | 03, 12 and 15 | 01, 03, 04 | A low, separate divided highway and stationary rest-area shelter sit across the southern plain. Moving highway traffic and intermittent puddles distinguish the scales. |

Follow L2-064–066 and L2-159–160, ADRs 0021, 0023, 0030, 0034 and 0035, and the performance design. Like Caribana’s skyline, the ridge keeps its position while near crews and vehicles move on the ride clock. Chunk the static pits and timing equipment, instance the moving detail and release it on exit. Preserve the original visual identity on both graphics backends. Measure two submitted-frame samples of 60 moving seconds on the simulated tablet. [Reference credits](../../../worlds/bonneville/SOURCES.md)

## Indianapolis Brickyard (#2087)

For #2663, sample the Caribana pilot’s unpainted aggregate in world metres. Keep the baked brick colours, staggered joints and banking. Use finer, lower contrast grain on the fired clay than on the asphalt. Preserve the long scuff pattern to break up repeats. Use the existing ground material and release the repeating WebP with the course. Compare the approach at 725 m and the brick strip at 3,996 m in Low WebGL 2.

Map Select currently lacks a race catalogue entry for *90-Second Extended Accelerations*. The original class renderer’s 400 m repeating straight includes brickwork, pit crews, a waving starter and a fixed Pagoda. Its two existing rider captures document a correction that keeps the tower upright in bends. Preserve these features on the 12.00 km class course. No separate issue with Brickyard rider feedback appeared in the title search. [Original captures](../../../screenshots/brickyard/README.md)

Use one physical 4.00 km oval for three laps. The 19 effort stages retain their original timestamps and targets. In the course file, distance increases through the repeated coordinates. Model the trackside structures once so each lap sees identical sightlines and the final brick strip is the starting strip. Four constant-radius left turns link the front and back straights to two short chutes. Crossfall increases smoothly to nine degrees in each turn. The riding line stays level, with zero climbing across the class.

| View from the saddle | Real references | Game views | What the rider sees |
| --- | --- | --- | --- |
| Yard of Bricks and Pagoda | 01–03, 10–11, 13 | 01, 05 | A single yard of staggered reddish bricks crosses rubbered grey asphalt. Stepped glass bands and projecting steel decks silhouette the Pagoda to the left. |
| Pit exit and Turn One | 04–09, 12 | 02, 03 | A continuous white wall and catch fence follow the banking. Distinguishable stand tiers, roof trusses, crowd patches and pit-lane paint show the scale of the front straight. |
| Short chute and infield | 06–09, 15 | 02, 04 | Open fairways, sand bunkers, groves and a low museum sit inside the oval. They reveal the long sightline across the infield and summer cloud against a flat horizon. |
| Turn Four and finish | 01–05, 12–14 | 01, 03, 05 | A numbered, narrow scoring pylon precedes the fixed Pagoda. The flag stand, airborne balloons and roof flags move on the ride clock; the distant stands stay still. |

Use Caribana’s layered grandstand and fixed skyline as the reference for crowd scale and depth. Merge the stand fascia, benches, pit boxes and spectators into spatial chunks, and keep the distant tower silhouette whole. Batch repeated moving details into bounded buffers owned by the course scene and release them when the rider leaves. Compare six matched Low/WebGL 2 rider views and take separate 60-second samples on the front straight and the Turn Four approach, including actual submitted frames, p95 and longest interval and peak draw calls. Follow journey 8, L2-064–066 and L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035. [Credited references](../../../worlds/brickyard/SOURCES.md)

## Brighton Pride (#2088)

Brighton has a class-world colour preset and a gentle cadence-driven bend. Map Select has no authored course for the 13 stages of *Emily’s Short Mix*. Restore the credited reference set, then load a Blender course lazily from the race catalogue. Three circuits join the lower westbound Madeira Drive to a slightly higher eastbound Marine Parade. Their combined 13.075 km follows the original class timestamps. Scale the linking ramps to the class and keep the pier, i360, lift and railway in fixed positions. No earlier Brighton issue appeared in the title search.

| Position | Real / game references | Rider-visible geometry and motion |
| --- | --- | --- |
| Madeira Drive and colour guard | Real 01–06, 07; games 01–03 | The road runs beside the cliff, with barriers between riders and performers. Alternate original rainbow and Progress Pride banners, dancers, colour guard, a decorated float and an open-top parade bus. Vary faces, sleeves, skin tones and costumes. |
| Cast-iron terraces and railway | Real 07–09, 13; games 02 and 04 | Green arches with spandrels, slender columns, upper balustrade and lift roof frame the inland side. Sleepers and twin narrow rails run above the shingle. A small electric carriage passes independently. |
| Pier and Channel | Real 10–13, 15; games 01 and 05 | Repeated dark piles support a long white pavilion with distinct domes, lights and the silhouette of a ride near its seaward end. Pebbles and timber groynes separate the promenade from grey-green water. The observation pod appears on its slender western mast. |
| Marine Parade return and spectators | Real 01–06, 12 and 14; games 03–05 | Cream stucco terraces, bow fronts, balconies and cornices stand above the cliff. The elevation exposes the beach and lower procession from a second angle. |

Follow the Caribana separation of close performers, a recognisable middle-distance landmark and fixed horizon. Batch the static crowd and ironwork, share flags and vehicle materials, move the parade using ride time and release all geometry and textures when leaving. The supplied images guide proportions and remain reference-only. Compare rider views against the existing race and take two 60-second moving samples at 1024 × 768, DPR 1, 4× CPU throttle on Low/WebGL 2, reporting submitted FPS, intervals and draw calls. See journey 8, L2-064–066 and L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035. [Reference credits](../../../worlds/brighton/SOURCES.md)

## Brooklyn Bridge Commute (#2089)

The class renderer has a Brooklyn colour preset. Its music is *Beautiful Boom Bap* by Music_Unlimited, specifically praised as the rider’s third favourite. Keep the existing music assignment. Map Select lacks the 22-stage class course. Bring *Get to Work on Your Cycling Fitness* to Race as a 10.70 km morning ride. Take the raised promenade across the East River, turn through connected city streets, return to Brooklyn and cross once more to finish in Manhattan. The eastbound view looks back toward Brooklyn; the skyline stays fixed. [Rider feedback #938](https://github.com/QuinntyneBrown/ride/issues/938)

| Rider viewpoint | Real and game references | Treatment |
| --- | --- | --- |
| DUMBO to the rising deck | Real 04, 10–11, 15; games 01, 05 | Bonded red brick, industrial window bays, cobbled joints and the Manhattan Bridge down a side street introduce the ascent. |
| Near granite tower | Real 01–04, 12, 14; games 01–03 | Give each opening a pointed spring and deep stone reveal. A central pier and two buttressed outer piers meet a stepped crown. Baked stone courses and recess shadows read at Low. |
| Timber promenade and midspan | Real 01, 05, 08, 12–14; games 01, 03–04 | Worn transverse planks, a painted line, iron rails and vintage lamps place the rider above the traffic decks. Main cables sag between the towers; the diagonal stays fan to the edge and the suspenders run vertically. |
| Manhattan landing | Real 05–09, 11, 14; games 02, 04–05 | Set the faceted spire of One World Trade Center among several distinct Financial District silhouettes. Directional morning light picks out their east elevations. A ferry crosses the moving river below the neighbouring bridge. |

Use Caribana’s fixed skyline and staged levels of street detail. Merge static cables and lamps into local spatial chunks. Share bounded instance buffers for commuters, yellow cabs and cars; animate them on the ride clock without moving the deck beneath the rider. Release every buffer and material on exit. Supply paired Low/WebGL 2 views and separate tower and midspan moving measurements with 4× CPU throttle. Trace to journey 8, L2-064–066 and L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035. [Reference credits](../../../worlds/brooklyn/SOURCES.md)

## The Bund, Shanghai (#2090)

The class world has a Bund palette. Race lacks a physical course for *30 Minute High Cadence HIIT*. Its 23 intervals total 1,803 seconds. Run three flat laps along a raised promenade beside the Huangpu, with a northern turn near Suzhou Creek and a return along Zhongshan Road. Use that curve to frame the landmark group across the river from rider height, keeping all four towers on the same bank. Catalogue, timing and progression use the original class. No separate rider-feedback issue appeared in the title search.

| Viewpoint | Photographs and games | Geometry and light on Low |
| --- | --- | --- |
| Golden Bund facades and Peace Hotel | Real 01–04, 07, 13–15; games 03–05 | Floodlight the ashlar pilasters and cornices, colonnaded dome, Customs House clock tower and green pyramidal hotel roof. Keep the raised paving and rail distinct from the broad boulevard. |
| Pudong bend | Real 05–06, 11–12; games 01–03 | Model the Oriental Pearl’s splayed legs, two spheres and antenna, Jin Mao’s stepped tiers, the Financial Center’s trapezoidal opening and Shanghai Tower’s twisting taper. The dark water carries broken reflections between a barge and lit cruise vessel. |
| Huangpu Park | Real 02, 07–09, 12; games 01–02 | Low tree canopies frame the three rising blades of the People’s Heroes monument. Tourist pairs and groups gather at the rail, leaving the race lane clear. |
| Waibaidu crossing | Real 08–10; games 03–05 | Fixed steel through-truss portals, overhead bracing, riveted lower chords and a green wash form a short enclosed sightline before the southern return. |

Use Caribana’s fixed skyline and foreground crowd depth. Bake facade uplights and major LED lines into the geometry, batch the moving people and traffic and animate the water and boat on race time. The waterfront remains legible on Low without screen-space reflections. Release all dynamic buffers and materials on leaving. Compare matched rider views and sample a full minute on the promenade and bridge approach with 4× CPU throttling. Trace journey 8 and L2-064–066, L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035. [Reference credits](../../../worlds/bund/SOURCES.md)

## Sa Calobra, Mallorca (#2092)

The existing GCN *Aerobic Cadence Workout With Team Sky* already has a purpose-built world. Its class uses four stages (300, 1,180, 20 and 330 seconds). The race catalogue must expose the same class progression. In #921 the rider singled out the concept, camera and movement alongside Ibiza. Keep the existing hot spring light, fluted limestone, seeded goats, team car with roof-mounted bikes and unlined ribbon of asphalt. Capture the current chase camera and bend entry before altering the view. Use a continuous ride clock for moving vehicles and riders, including after pause.

Map Select → Race Setup → Race → the lazy world renderer → the Sa Calobra scene. The current scene already builds the cove, rock fins, vegetation, parapets and mountain backdrop. Its mountain carries twelve disconnected legs, and its knot consists of a torus and solid block. Build a continuous 26-bend route and a real open passage under the knot. Align the bridge soffit, road grade and retaining wall so the approach, underpass and upper deck read as views of the same structure. Preserve the chase camera’s height above the road, the bend-following look-ahead and smooth frame-to-frame placement that earned the earlier feedback.

| Rider view | References | Visible detail |
| --- | --- | --- |
| Port and gorge | Real 04, 12–15 and games 01, 04 | Small working waterfront, dark blue cove, rough shaded limestone fissure, trees breaking into the bright sun. |
| Stacked mountain road | Real 03, 05–08 and 15, games 01–03 | Low stone walls on the drop, grey cut faces on the inside. Separate the near road, opposing legs and distant Puig Major through parallax and haze. |
| Nus de sa Corbata | Real 01–02, 06, 09 and 11, games 02–03 | Distinct approach under the stone deck, 270-degree turn back onto it, parapet coping and arch shadow. |
| Coll dels Reis | Real 03, 08 and 10, games 01, 04–05 | Brown pass sign, stone café and parked bikes beside regrouping riders. A coach negotiates a bend clear of the rider lane. |

Reuse shared materials and bounded rider and vehicle parts on both rendering backends. Keep distant legs and peaks cheap on Low, with individual masonry, worn asphalt and shadows nearest the rider. Dispose all owned textures, meshes and shared buffers on exit. Compare matched views against the old class and the 20 credited images. Measure actual draws during two moving minute-long Low/WebGL2 samples, including the busiest knot approach, on the same throttled tablet settings as Caribana. Record p95, longest interval, peak calls and both HUD distances.

## Passo Campolongo (#2093)

Journey 7 reaches a class scene with a recycled forest road, chairlift, sign and rifugio. Keep the summer light, lift movement and the two distinct mountain silhouettes. Map Select must offer the eleven stages of GCN’s *Intense Climb: Passo Campolongo*, lasting 21:50 over 8.235 km. The independent race climbs from Corvara at 1,568 m to the 1,875 m sign. A title search found no separate rider-feedback issue.

| View from the saddle | Reference decisions |
| --- | --- |
| Corvara | Real 03, 07–08, 10, 12 and 14 establish white plaster, dark timber balconies, church scale and the position of Sassongher behind the village. Retain multilingual place names. Game 04 places the next turn above the rider’s shoulder. |
| Lower bends | Real 01–05 and games 02, 03 and 05 guide tree spacing, guardrails, smooth asphalt and chevrons. Model the opposing return leg on the same slope. |
| Ski crossing and meadow | Real 05, 06, 11 and 13 show clear pistes through the forest, suspended cabins and brown-and-white cattle. Game 01 guides the open sightline between cyclists and meadow. |
| Saddle | Real 06, 09, 11 and 15 guide the wide pasture, pale stratified Sella wall and surviving snow. The rifugio, signed altitude and Piz Boè complete the climb. |

Use the existing Sella Ronda Blender kit’s Corvara buildings and hotel details where their proportions match the reference images. Keep a single fixed Sassongher horn above the village and a separate flat-topped Sella massif and Piz Boè. Place the near forest, middle-distance pasture and distant cliff tiers at different physical depths. Merge static parts by visible road section. The lift follows fixed support towers and gently sagging spans. A bounded set of chairs and cattle update on race time and release their materials and geometry when the scene closes.

Trace Map Select through Race Setup to the lazy course renderer, the same-origin GLB, physical elevation and original interval plan. Preserve the two rendering backends and the existing HUD. Compare rider-height captures with the original course at matched distances. Count submitted frames, draw calls, p95 and longest frame through two moving Low/WebGL2 samples. Keep these captures and benchmarks opt-in.

## Cabot Trail (#2091)

Journey 7 currently reaches a generic rolling Cabot class world with its own bend, grade and clear morning lighting. Give Map Select a physical route for GCN’s 60 Minute Endurance Intervals. Retain all seven original stages, cadence, target resistance and 60:00 duration. Compress the geography to 25.075 km. No other Cabot Trail rider-feedback issue appeared in the title search.

| Rider viewpoint | References | Geometry on Low |
| --- | --- | --- |
| Chéticamp harbour | Real 10–12 and 14, games 02 and 05 | A timber wharf on piles and moored fishing boats sit below clapboard houses. Saint-Pierre’s square tower and silver spire rise above the roofs against the hills. |
| French Mountain | Real 01–06, 08 and 13, game 04 | Switchbacks follow a rock cut on one side and gravel shoulders, guardrail and Gulf on the other. The next section of road remains visible across the slope. |
| Highland plateau | Real 07, 09, 12 and 15, games 01 and 03 | Break the spruce canopy around bog pools. A yellow diamond with a dark moose silhouette stands before a grazing animal. Rust and gold maples cluster on the slopes below the spruce. |
| MacKenzie lookout | Real 03, 05–08, 13 and 15, games 02 and 04 | A gravel pullout overlooks successively paler headlands, the river valley and the descending road. The sea keeps a single elevation through the switchbacks. |
| Pleasant Bay | Real 10–11 and 14, game 05 | The road drops into the village. The fishing boat’s high bow, wheelhouse, working deck and trailing dinghy distinguish it from the wharf. |

Use the existing catalogue and Race Setup path into the lazy authored-course renderer. Read the arc-length course JSON and GLB from the ride's same-origin course assets. Bake cliff strata, roadside wear and canopy shade into shared geometry. Keep the far headlands in fixed coordinates like Caribana’s Toronto skyline. Merge local details into distance-culled sections. Use shared geometry for boat and animal parts on both backends, seed variation at construction, update from race time and dispose on departure. Keep class progression and HUD on the existing race engine.

Measure two sixty-second samples from the normal race entry with the simulated bike, nine seconds of warm-up, Low/WebGL2 and fourfold CPU throttle. Capture matched rider views before and after and record actual submissions, display callbacks, p95, longest interval, peak draw calls and advancing HUD distance. The performance and capture suites stay opt-in.

## Cypress Mountain (#2108)

The catalogue records the old version at 35%. Its mountain terrain supplies a climbing gradient and coastal colour. The normal entry needs a dedicated map for the historical class and a course that places each lookout, bridge and ski station at a fixed point. Keep the existing race HUD, the class plan and the foreground cyclists’ scale. L1 Race, the ride-a-map journey, L2-064–066 and L2-159–160 cover this route. ADRs 0021, 0023, 0030, 0034 and 0035 govern loading, rendering and Low. The performance design covers the moving tablet sample.

| Rider view | Local detail | Reference |
| --- | --- | --- |
| Lower forest, 0.08 km | Tall narrow conifers, broken canopy, wet lane and climbing cyclists | Real 09, 10, 13 and 15. Games 01 and 02 |
| Lower switchback, 2.67 km | Broad asphalt return, concrete barriers, chevrons and a cut slope | Real 01 and 09. Games 01 and 05 |
| Highview, 5.65 km | Turnout, viewing plaque, two suspension towers and downtown beyond the inlet | Real 01–04, 08 and 12. Games 02 and 03 |
| Howe Sound, 9.32 km | Forest gives way to blue islands and overlapping coastlines | Real 09, 11 and 14. Games 02 and 05 |
| Upper mountain, 14.54 km | Black Mountain, Strachan and twin Lions with cleared ski runs | Real 07, 11 and 15. Games 01–03 |
| Ski area, 17.94 km | Timber lodge, lift terminal, visible moving chairs and warmer light | Real 05–07. Games 03–05 |

Map Select → Race Setup → Race loads the historical plan, then the world-specific course through the lazy renderer. The road centre line supplies the route panel and the physical camera. Fixed low-poly geography and bounded forest batches keep the horizon steady while near trunks pass the rider, following Caribana’s separation of near and far detail. Low uses the same skyline and chair silhouettes as the higher tiers. Clock-driven cyclists and chairs release their shared meshes and materials on exit. Compare six original and revised rider views, then count submitted frames in the two one-minute samples at 55 m and 5,400 m.

## Yorkshire Dales (#2109)

The class-world inventory rates Yorkshire Dales at 35%. The existing scene sets the moorland palette. The class needs its own catalogue entry and landmarks on a fixed road, with working walls, sheep, barns, exposed moor and a race-day crowd at the crest. Map Select → Race Setup → Race loads the original Race Winning Intervals plan and lazily opens the native Dales course. Its centre line drives the HUD grade, cyclist and camera together. L1 Race, the ride-a-map journey, L2-064–066, L2-159–160 and ADRs 0021, 0023, 0030, 0034 and 0035 apply.

| Rider view | Composition on Low | References |
| --- | --- | --- |
| Hawes, 0.08 km | Rough grey fronts, shop doors, yellow bikes and rose bunting close to the road | Real 06, 07, 13–14 and game 01 |
| Valley barns, 3.26 km | Patchwork fields, limestone joints and detached barns in the middle distance | Real 08–10, 13, 15 and games 01 and 03 |
| Exposed edge, 7.48 km | A narrow lane, thin white posts and an open fall into Swaledale | Real 01–05 and games 02 and 03 |
| Final ramp, 9.12 km | The crowd and waving flags flank the painted lane. Heather covers the crest | Real 02–07 and games 02, 04 and 05 |
| Flock, 14.52 km | White fleeces and black faces at the green verge below the heather | Real 03, 09, 12–13 and games 01 and 03 |
| Muker, 22.88 km | Stone cottages and pubs rise above the valley floor | Real 08–11, 14–15 and games 01 and 04 |

Bake the far fells and field walls in stable coordinates so they stay fixed behind the moving verge, as Caribana’s skyline does behind the parade. Chunk near walls and use shared bounded geometry for sheep, cloth and the crowd. Preserve the gate openings and grazing scale on Low. Release the scene, material and animation state on leaving the race. Compare six matched rider views. Count submitted frames over a minute at Hawes and again with the crowd visible, with the tablet settings in the performance design.

## Daytona Beach Sand (#2110)

The inventory records 74% implementation and a 33/100 visual score. DaytonaStreet already has packed tyre tracks, wet and soft sand ribbons, moving foam, lifeguard towers, umbrellas, strollers, stock cars and a start tree. Its 400 m loop repeats the pier and hotel silhouettes. [Rider feedback #905](https://github.com/QuinntyneBrown/ride/issues/905) praises the low-memory ride. Keep its pooled surface and people. Give the stepped Hilton, Bandshell, pier and amusement rides separate positions along Tide Line. Map Select → Race Setup → Race loads the original Drag Race plan and its dedicated course. The same flat physical centre line positions the cyclist, HUD and nearby props.

| Rider view | Composition on Low | Reference |
| --- | --- | --- |
| Start, 0.08 km | Grooves and low reflected sunlight on packed sand | Real 01–04, games 01–02 |
| Beach traffic, 0.71 km | Slow cars on the shore side of the ramp, separated from the tide-line race | Real 01–02 and 06, games 01 and 03 |
| Hilton, 2.33 km | The stepped mass and balcony rows rise landward of umbrellas | Real 04–06, 09–10 and 12, games 03 and 05 |
| Bandshell, 3.48 km | Coquina arch and towers, seating terrace and boardwalk approaches | Real 06, 12–13 and 15, games 03–05 |
| Pier, 3.83 km | Low diagonal pilings and the restaurant cross the surf, backed by the wheel and Sky Coaster | Real 03, 07–08, 11, 13–14 and games 01, 03 and 05 |
| Southern shore, 6.62 km | Lifeguard huts, ramps, loungers and Atlantic breakers continue beyond the pier district | Real 01–04, 09–10 and 12, games 01–02 |

As in Caribana, the foreground follows race time while the skyline remains fixed. Use packed static geometry for the pier and hotels, bounded pools for cars and waves and shared materials for repeating beach furniture. Dispose the loaded assets with the course. L1 Race, the ride-a-map journey, L2-064–066, L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035 apply. Capture the six viewpoints before and after and measure actual moving frames at 45 m and 3,370 m.

## Death Valley (#2111)

Select Death Valley in Map Select, open Race Setup and start Badwater Road. The maps catalogue supplies the Sufferfest plan and the dedicated course supplies the centre line, camera and physical gradient. The inventory records 80% implementation. Earlier iterations added modelled ridges, dunes, parasols, ravens and a roadside crowd (#310, #312, #314 and #315). The existing scene repeats the aid station, sign and thermometer on a short loop. Keep the salt and scrub variation, hot-air shimmer and raven flight. Place the two landmarks at their own distances. Concentrate people at the Badwater trailhead and Furnace Creek so the long stretches between still feel empty.

| Rider view | Composition on Low | References |
| --- | --- | --- |
| 0.08 km | Twin yellow lines cross sun-bleached asphalt beneath the near Black Mountains. | Real 01–02, 09–10 and game 01 |
| 0.89 km | The Badwater elevation sign, timber boardwalk and shallow brine mark the edge of the basin. | Real 03–06 and games 01–02 |
| 2.28 km | Raised polygon rims cross the bright flats below the distant Panamint Range. | Real 04–08, 15 and games 02–03 |
| 4.63 km | Gravel fans spill from banded canyons into low clumps of creosote and desert holly. | Real 09–10, 14–15 and games 01 and 04 |
| 7.74 km | A stepped series of golden Mesquite dune crests rises above the road mirage. | Real 11–13 and games 03–05 |
| 9.07 km | The Furnace Creek thermometer rises beside the shaded race aid stop. | Real 03, 09, 13 and games 02 and 05 |

Use Caribana’s fixed skyline technique to separate the Panamints from the near alluvial fans and roadside salt edges. Bake canyon strata and dune lee slopes into vertex colours. Pool foreground scrub and wildlife, update the mirage and wingbeats on the ride clock, and release geometry, maps and materials when the course closes. The valley landmarks are condensed to the original workout. L1 Race, the ride-a-map journey, L2-064–066 and L2-159–160 trace to the performance budget and ADRs 0021, 0023, 0030, 0034 and 0035. Measure submitted frames beginning at 540 m and 8,560 m and capture six paired rider-height views with the HUD.

## Diwali, Marine Drive (#2112)

The world inventory lists a 35% concept. The original workout exists in the historical class catalogue, while the race has no dedicated Blender course or physical seafront. Map Select → Race Setup → Race must load the 22 stages and the authored centre line together. Use the historical 25:05 workout length and extend the arc of Marine Drive along its 10.163 km ride. A search of the repository’s GitHub feedback for Marine Drive located the feature issue and no separate rider report.

| Rider view | Composition on Low | References |
| --- | --- | --- |
| 0.08 km | Nariman Point towers and the first gold lamps frame the dark bay. | Real 01–04, 07–08 and games 01–02 |
| 1.27 km | Rounded balconies, vertical fins and pastel walls overlook parked black-and-yellow taxis. | Real 04–07, 14 and games 02–04 |
| 2.68 km | Akash kandil lanterns, oil lamps and rangoli cluster outside the apartment entrances. | Real 05–06, 11–13, 15 and games 03 and 05 |
| 4.84 km | The sodium lamps arc around the bay, with visible gaps between them and the far skyline. | Real 01–03, 07–08 and games 01 and 05 |
| 6.46 km | Fireworks rise above the sea wall and colour the water behind families on the promenade. | Real 03–04, 08–12 and games 01, 03–04 |
| 9.21 km | Malabar Hill rises across the water beyond Chowpatty and the last light-wrapped palms. | Real 01–03, 07–08, 11 and games 03 and 05 |

Bake bevels, balcony shadows, tetrapods and the far silhouettes into section geometry. Give the recessed round balcony corners and stepping rooflines the same attention Caribana gives its CN Tower. Reuse static lamp pools and reflections at Low. Bound the festive crowd, firework trails and taxi draws, move them with ride time, and dispose their shared assets with the renderer. Roadside lamp spacing and fixed views across the bay should read at riding speed. Capture the six views before and after and measure submitted frames at 55 m and 6,040 m. Apply L1 Race, the ride-a-map journey, L2-064–066 and L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035.

## Neon Docklands (#2113)

Map Select → Race Setup → Race already loads the native docklands GLB and its course file. The historic class inventory describes one-minute punches. The live map has eight 30-second work intervals within 17 stages and 30:00. Preserve that shipped plan, all resistance and cadence values, the 21.6 km centre line and its 120 m of climbing. The inventory records 85% implementation and 35/100 visual quality. The current generator repeats paired rectangular pylons with fanned stays, boxes for hulls and superstructures, and sheds with few loading-bay details. Keep the existing wet asphalt (#317), drizzle (#68), umbrellas (#76, #285) and neon signage (#47, #212) as visual references.

| Rider view | Composition on Low | References |
| --- | --- | --- |
| 0.08 km | Wet paint and mooring furniture lead away from the port start. | Real 04–05 and games 01–02 |
| 1.32 km | Floodlit brick canal warehouses rise in gabled bays behind waterside cafés. | Real 06–08, 13–15 and games 02–03 |
| 4.05 km | The inclined white cable-stayed pylon rises above the first effort ramp. | Real 01, 09–10 and games 03–04 |
| 6.50 km | Twin illuminated pylons stand above the second effort and its water reflections. | Real 02–05 and games 01 and 04 |
| 8.17 km | A passenger liner, tall-ship rigging and the ferry landing mark the terminal. | Real 05, 11–14 and games 02 and 05 |
| 10.78 km | A series of lit steel arches encloses the effort deck above the black water. | Real 01–04, 10, 14–15 and games 03–05 |

Adapt Caribana’s layered street and skyline by keeping existing towers fixed, placing ship and bridge silhouettes at their real course distances and adding nearby people and wet quay fittings. Share hull, porthole and promenade materials. Batch repetitive handrails, moorings and brick details by section. The ferry and walkers use the ride clock and release their geometry and textures on exit. Measure submitted frames at 60 m and 8,150 m on Low and inspect matched views. Trace to L1 Race, the ride-a-map journey, L2-064–066 and L2-159–160, the performance design and ADRs 0021, 0023, 0030, 0034 and 0035.

## Dolomites (#2114)

Map Select loads the seeded Dolomites map after two stars on Cliffside Coast. Race Setup and Race resolve its native course JSON and GLB through the lazy world library. Preserve its physical centre line, all 17 stages, 30:00 duration and existing grade. The current generator provides a guardrail, generic mountain scenery, conifers and repeated chalets. Distinguish all three massifs, the three village centres, larch fringes and a crossing lift on this same SS242 alignment. The feedback search found the current issue as the only Dolomites-titled issue.

| Rider viewpoint | Low-tier target | Sources |
| --- | --- | --- |
| 0.08 km | Ortisei’s onion dome rises above timber balconies and flower boxes. | Real 01 and 04, game 04 |
| 2.10 km | Mown meadows and hay huts open a view to the pale Sassolungo wall. | Real 02, 03, 05 and 14, games 01 and 05 |
| 8.40 km | Santa Cristina’s white church steps up the hillside above the SS242. | Real 06, 09 and 10, games 02–03 |
| 15.10 km | A gondola crosses the valley above the spruce canopy and lime-green larch. | Real 03, 09, 10 and 14, game 02 |
| 23.50 km | The Geisler needles rise beyond a fenced meadow and a low stone wall. | Real 08, 11, 12 and 15, games 01 and 05 |
| 32.60 km | Behind Selva’s Tyrolean hotels, the plateau of the Sella closes the valley head. | Real 03, 07, 08 and 13, games 03–04 |

Follow Caribana’s separation of foreground batches from fixed skyline geometry. Work in the course coordinate system, build the three village groups at their own chainages, and share repeating balcony, stone-wall and tree materials. Use the existing course cableway and ride clock for a moving cabin. Dispose of scene geometry and textures on leaving the race. Measure real submissions near Ortisei and Santa Cristina with the HUD visible, and compare the matched views against the existing ride. See the performance budget design and ADRs 0021, 0023, 0030, 0034 and 0035.

## Dubai Marina (#2115)

The class uses DubaiStreet with shared Yachts, Crowd and Ribbons, a 75-storey twisting Cayan Tower, UAE flags, window textures and lit water. Feedback #923 ranks its ride alongside Ibiza, Sa Calobra and Amsterdam. Keep the pale promenade, boat silhouettes, terraced podiums, dusk palette and glass reflections. The current race catalogue has no Dubai Marina entry. Add the historical 14-stage GCN Training class Sprint Into the Effort through Map Select and use the source timings to drive the native course. Its 20:00 ride covers 8.600 km and the low approach to the pedestrian bridge adds 3 m.

| Rider viewpoint | Composition on Low | Reference IDs |
| --- | --- | --- |
| 0.08 km | Amber promenade lamps and brushed rails lead into the blue hour. | Real 01–03 and games 01, 05 |
| 0.78 km | Cayan Tower twists through a quarter turn above the far bank. | Real 03, 06, 14–15 and games 01–02 |
| 1.65 km | Stern-to yachts and a timber dhow are moored against the lit pontoons. | Real 04–05, 07 and 13, games 02 and 04 |
| 3.43 km | Palm planters, café terraces and spectators line the sprint barriers. | Real 08–09, 11–12 and games 02 and 05 |
| 5.64 km | A low bridge crosses the canal and its warm underside reflects in the water. | Real 01, 08–10 and game 04 |
| 7.76 km | Ain Dubai’s illuminated rim rises beyond the marina mouth. | Real 03 and 14 for skyline scale, game 03 for the observation wheel |

Place Cayan Tower, pedestrian bridges and Ain Dubai in fixed world coordinates. Group the static pontoons, cafés, balcony bands and palms into visibility sections. Reuse the class’s yacht and figure proportions and wardrobing. Use ride time for the bobbing dhow and rippling reflections. Share their surfaces across both rendering backends, and dispose of geometries, materials and texture maps on exit. Caribana’s tapered landmark and near-to-far parallax inform the tower, the boats alongside and the distant skyline. Consult ADRs 0021, 0023, 0030, 0034, 0035 and the performance budget design. Capture the six matched race views and measure two one-minute Low rides.

## Edinburgh Fringe (#2116)

EdinburghStreet already animates a juggling cascade, with stone façades, crowds and Fringe posters. Rider feedback #911 asks to keep its look and feel. The race catalogue has no Edinburgh entry. Use the original 17 stages of GCN Training’s 20 Minute HIIT to make its 20:00, 8.655 km race accessible from Map Select. The climbing route condenses the lower Canongate, High Street, Lawnmarket and Castlehill into a sequence sized to the workout. Bends and changing rooflines reveal the church spires before the Esplanade opens out.

| Viewpoint | Rider-height target | Sources |
| --- | --- | --- |
| 0.08 km | Granite setts rise between tall stone lands and narrow closes. | Real 01–02, 06 and 15, games 01 and 05 |
| 1.34 km | The Tron Kirk spire marks the entrance to the High Street. | Real 02, 06–07 and 13, games 02 and 03 |
| 2.57 km | A juggler and a fire performer draw separate audience circles on the setts. | Real 01–05 and 12, games 03 and 05 |
| 4.68 km | Four open Gothic ribs support the crown above St Giles’ Cathedral. | Real 08–11, games 02 and 04 |
| 5.41 km | The Heart of Midlothian is picked out in the paving by the west door. | Real 08–11 and game 01 for the scale of the paving |
| 8.39 km | The street opens onto the Esplanade below the Castle on its rock. | Real 13–15, games 04 and 05 |

Give the Castle, St Giles and Tron Kirk separate fixed silhouettes, following Caribana’s landmark parallax. Batch the setts, stone surrounds and street furniture, retain the juggling cascade, and add fire and damp-stone highlights on ride time. Keep temporary stages, flyering queues and the Heritage Heart clear of the racing line. Group spectators and posters by visible section and release every owned texture, material and geometry on exit. Consult the performance budget design and ADRs 0021, 0023, 0030, 0034 and 0035. Measure the opened race with the six matched views and two minute-long tablet runs.

## Engadin Lakes (#2117)

The original class supplies a clear alpine day, gentle bends and the 28 stages of GCN’s 60 Minute Turbo Trainer Class. Its scene is selected in `worlds.ts` and lit in `world-renderer.ts`. The race catalogue has no Engadin entry. Add its 24.625 km lakes road to Map Select with the unchanged 60:00 plan. The route follows the sequence of the real lakes, compressing the distances to the class. A search for Engadin-specific rider feedback found the current issue.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Maloja, 0.08 km | White edge markings, yellow cycle lane, granite kilometre stone and road converging below the peaks. Real 01–03, games 01 and 05. |
| Lej da Segl, 3.14 km | Near shore, reflective water and larch-covered far bank occupy distinct depths. Real 05, 07, 14 and 15, games 02 and 04. |
| Sils, 7.44 km | White houses with painted surrounds, pasture cattle and split-rail fences line the village approach. Real 02, 04 and 14, games 02 and 03. |
| Silvaplana, 12.82 km | Kites and their riders track the lake below Corvatsch. Pines and larches frame the far shore. Real 07 and 09–10 establish the shore, games 01 and 04 the rider scale. |
| Railway, 19.36 km | A red Rhaetian passenger train runs alongside the rider, with overhead wire and station platforms. Real 11–12, game 03. |
| St. Moritz, 23.91 km | The hotels step up the hill toward the characteristic leaning tower and church. Real 06, 08 and 10–13, games 04–05. |

Keep the Corvatsch and Bernina skyline fixed in world space, as Caribana does with the Toronto landmarks. Fence rails, near trees, rocks and villages should pass independently of the mountains. Bake the road and shore profile in Blender under ADRs 0034 and 0035. Load any animated content with the Engadin course in the existing world library under ADR 0030. Advance the kites and the red train on ride time. Use one set of shared materials and window the roadside batches. Dispose of textures, materials, geometry and scene objects on exit. Preserve Chromium WebGL 2 and WebGPU under ADR 0021, and keep the physical course aligned through its bends under ADR 0023. Follow the performance design for a nine-second warm-up and two moving sixty-second samples, with paired rider views at the six chainages.

## Mount Etna (#2118)

The original EtnaStreet sets loose blocks and broom on a cinder verge. It animates summit steam, white off-road buses and crater walkers. Issue #948 reports suspended birches and flow blocks where the ground flattens by the road. Sample the same terrain height for the native road cuts, birch roots and lava footings. Retain the half-buried house, snow pockets, yellow flowers, buses and the windward drift of the existing plume. Map Select currently has no Etna race. Supply a 12.885 km physical climb for the 14 stages of GCN Training’s Go Until You Blow, with 798 m of ascent.

| Rider viewpoint | Composition and source |
| --- | --- |
| Opening, 0.08 km | A dark cone behind the clinker and pale road markings. Real 02–03 and 14, games 01–02. |
| SP92, 2.28 km | Stone-edged hairpins cut through older black flows with birch and broom. Real 01–05, games 03–04. |
| Coastal outlook, 4.76 km | A break in the downhill bank reveals the blue-grey Ionian horizon. Real 01 and 05 establish the slope and haze, game 05 the moving sightline. |
| Silvestri, 8.38 km | Oxidised cinder rims and walkers stand out against black lava and harsh sunlight. Real 07–11 and 15, games 01 and 03. |
| Refuge, 10.74 km | Chalet gables, stone base, shop fronts, parking and white tour buses form the terrace below the cableway. Real 04, 06, 09 and 12, games 03–04. |
| Funivia, 12.18 km | Red gondolas hang from a sloping cable above the ash field under summit cloud. Real 13–14, games 02 and 05. |

Place the summit in world space as Caribana does with the CN Tower. Build the crater rims and switchbacks against the resistance-derived route, and group near-field cuttings in short visible sections. Load plume, walkers and gondolas with the Etna course, reusing the class movement where possible. Freeze each on pause and suppress motion for reduced motion. Dispose of textures, geometry, materials and ride-clock animation state on exit. Follow ADRs 0021, 0023, 0030, 0034 and 0035 for the graphics backends, road geometry, lazy world library and course assets. The performance design measures actual scene submissions after nine seconds of warm-up, on the opening climb and at the refuge.

## Fenland Time Trial (#2119)

The class world defines long straights, two-degree bends and a maximum work grade of 0.5%. The race catalogue lacks a Fenland course. Follow the existing eight-stage, 35:00 Tough Time Trial Efforts ride over 15 km, preserving its target resistance and cadence. Keep the horizon level except for the brief approaches to field crossings and the raised Great Ouse bank. The villages and waterways form a condensed route.

| Rider viewpoint | Composition and source |
| --- | --- |
| Drove, 0.08 km | A single strip of broken asphalt runs straight between ditches and peat fields. Real 01, 03–05 and game 04. |
| Drain, 2.46 km | Reeds and a farm-access bridge trace the Forty Foot Drain beside the lane. Real 02, 06, 09 and 15 and game 05. |
| Harvest, 5.45 km | Wind blows dust across the lane between wheat stubble and ridged dark soil. Real 05, 09, 13–14 and games 01 and 05. |
| Pump, 7.89 km | An old drainage windpump stands by the water, with taller white turbines on the far horizon. Real 10 and 14 and game 03 for landmark scale. |
| Ouse, 10.72 km | The lane climbs the grass bank to cross the Great Ouse above the fields. Real 08, 09 and 15 and games 02 and 04. |
| Ely, 13.94 km | Ely Cathedral’s west tower and crossing lantern rise beyond poplars and an isolated farm. Real 07 and 10–12 and games 02–03. |

Use short merged sections for the lane, sloped banks, crop rows and water. Fixed silhouettes behind the near reeds and poplars give the parallax of Caribana’s parade and CN Tower. Ely has two distinct high points, the west tower and the octagonal crossing lantern. Keep the turbine rotor centres on their towers. Move the blades, roadside dust and cloud shadows on ride time and hold them on pause. The Fenland course loads these resources with its native scene and disposes of their geometry, materials and textures on exit. Follow ADRs 0021, 0023, 0030, 0034 and 0035. Measure submitted frames on the opening straight and at the river crossing after nine seconds of warm-up.

## Fish Hill, Cotswolds (#2120)

The class defines a strong effort grade and tight bends. Its renderer uses amber light, dry ground and a general road palette. There is no Fish Hill race in Map Select. Preserve Leg Burner’s 16 intervals on an 11.6 km course from Broadway to the ridge. Put the steepest rise on the wooded scarp, with short descents on the upper pastures. A damp surface and pale overcast light preserve detail in the limestone.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Broadway, 0.08 km | Honey-coloured shop fronts and broad grass verges frame Broadway High Street. Real 03–04, 07 and 09, games 01 and 05. |
| Cottages, 1.06 km | A red phone box, thatch, wisteria and low garden walls mark the village edge. Real 05–06, 08–09 and 14, games 01 and 05. |
| Cutting, 3.72 km | A red-bordered grade sign and white lines lead into the steep A44 cutting beneath the beeches. Real 01–02 and 15, games 02 and 04. |
| Vale, 6.48 km | The wooded scarp opens to the patchwork fields of the Vale of Evesham. Real 12–14, games 02–03. |
| Pasture, 8.63 km | Sheep graze beyond a rough limestone wall beside the ridge road. Real 10–13, games 01 and 03. |
| Tower, 11.37 km | Three round turrets and a crenellated parapet identify Broadway Tower on the ridge. Real 10–11, game 04 for the approaching sightline. |

Place Broadway Tower at a fixed position, as Caribana does with the CN Tower. Build the turrets and battlements in three dimensions for the final approach. Separate the near wall, wooded scarp and distant patchwork vale. Batch cottages, coping stones, signs, gateposts and garden planting by section. Keep sheep movement and leaf motion deterministic on ride time and hold them on pause or reduced motion. Load the course, materials and moving figures on entry, then release each on exit. Follow ADRs 0021, 0023, 0030, 0034 and 0035. The performance design measures submitted frames on the High Street and in the beech cutting after nine seconds of warm-up.

## Mount Fuji Road (#2121)

The class defines a 3–7% ramp, repeated bends and a cool forest palette. Map Select has no Subaru Line race. Preserve the 11 intervals of 30 Minute HIIT Ramp Session on a 13.25 km course, beginning at 1,450 m and finishing at 2,305 m. Condense the lower approach and place signs at the physical elevations the rider passes. The fifteen photographs, five game views and source credits were recovered from Git history before choosing these compositions.

| Rider viewpoint | Composition and source |
| --- | --- |
| Toll, 0.08 km | The toll canopy spans the broad Subaru Line, with Japanese lane signs and dense forest behind it. Real 01–02 and 14, games 01 and 04. |
| Forest, 2.21 km | Conifers and pale birch trunks crowd the smooth first switchbacks. Real 01 and 04–05, games 04–05. |
| Okuniwa, 5.36 km | Gold larch and dwarf trees reveal the pale summit above rust-red scoria. Real 03–05, 07 and 09, games 01 and 03. |
| Lakes, 7.47 km | An open slope looks down over Lake Kawaguchi and the Yamanashi plain. Real 07–08 and 15, games 02–03. |
| Clouds, 9.84 km | Layered cloud lies below the road, with the summit clear beyond the scoria verge. Real 08–11, games 02–03. |
| Station, 12.91 km | Buses, timber-clad shops, waiting visitors and the red shrine gate mark the fifth station. Real 06, 09 and 12–14, games 01 and 03. |

As with Caribana’s CN Tower, fix Fuji in world coordinates so nearby branches move across its outline on bends. The near forest, far lake basin and cone occupy separate depths. Batch road furniture, birches and larch, swap to lower growth at the scoria shoulder, and keep small details near the bike. Draw a few translucent cloud layers below the overlook and keep the fifth-station shuttle on a short forecourt loop. Advance movement on ride time, freeze it on pause, and suppress motion for reduced motion. Load and dispose of course-specific geometry and textures with the world. Follow ADRs 0021, 0023, 0030, 0034 and 0035. Use the performance design’s nine-second warm-up and sixty-second submitted-frame samples in the forest and on the station approach.

## Furka Pass (#2122)

The class supplies repeated bends, effort grades and crisp alpine light. The catalogue has no Furka Pass race. Lay out a 20.025 km climb that starts at 1,757 m in Gletsch and finishes at 2,429 m. Retain the 15 stages and 45:00 duration of GCN’s 45 Minute VO2 Max Intervals. Place the hotel on the inside of the hairpin and establish the glacier basin on its own downhill terrain.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Gletsch, 0.08 km | Gletsch’s white chapel, stone hotel and road junction frame the valley-floor start. Real 09–11 and 13, games 01 and 04. |
| Pasture, 2.46 km | Cows graze on flowered pasture beside the lower stone kerbs. Real 08–09 and 13, game 04. |
| Hairpins, 6.72 km | Low walls trace the stack of switchbacks below the granite and snowfields. Real 03, 05, 08–10 and 12, games 02–03. |
| Belvedere, 12.28 km | The rounded red gallery of the shuttered Hotel Belvédère stands inside the hairpin. Real 01–02 and 06, games 04–05. |
| Glacier, 14.46 km | The fractured Rhône ice tongue, white protective blankets and meltwater lake lie below the road. Real 04, 06, 11 and 15, games 01–03. |
| Summit, 19.72 km | A yellow pass sign and delineators mark 2,429 m below the bare peaks. Real 05, 07, 12 and 14, games 02 and 05. |

Stage the nearest delineators and coping stones in front of the hotel and glacier basin, with Galenstock and Dammastock in fixed world positions like Caribana’s tower and skyline. Keep the hairpin arms clear of each other’s terrain. Draw the blanket seams, ice tongue and meltwater as separate surfaces so the rider can read their relationships on Low. The yellow postbus follows the actual turning road. Cows graze on the lower slopes and cloud rises from below. Tie motion to ride time, hold it on pause and honour reduced motion. Load and release each course-specific asset with its scene. Follow ADRs 0021, 0023, 0030, 0034 and 0035. Sample submitted frames after nine seconds of warm-up at Gletsch and the Belvédère bend.

## Col du Galibier (#2123)

The existing class repeats 360 metres of snow banks, Tour road paint, fans and flags. It already models the monument and La Meije. Preserve those subjects, the early-summer light and the moving crowd. A single ride from Map Select needs a continuous route, a tunnel branch and a legible summit sign. The 26.05 km route joins sections of both sides of the pass to fit the 60-minute workout. The high road stays open past the tunnel mouth.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Lachat, 0.08 km | Timber chalets and the river mark the Plan Lachat valley approach. Real 09–12 and 14, games 02 and 04. |
| Switchbacks, 6.72 km | White edge dashes, shale, low walls and chevrons lead around the exposed hairpins. Real 02–04, 08 and 11, games 02–03. |
| Tour, 11.52 km | Painted riders’ names lead past flags and fans on a narrow shoulder. Real 02–03 and 08, games 01 and 04. |
| Tunnel, 18.42 km | The stone portal takes the lower branch while the rider climbs between cut snow banks. Real 01 and 06–07, games 03 and 05. |
| Desgrange, 22.36 km | The carved granite memorial stands above the southern approach with La Meije across the valley. Real 05, 10 and 13, games 02 and 04. |
| Summit, 25.82 km | A rough stone plinth carries the altitude and both departmental signs. Real 03, 07, 13 and 15, games 01 and 05. |

The map catalogue supplies the original 20 class stages. CourseRenderer loads the Blender road, elevation samples and tier-appropriate scenery only when the rider enters the course. Use short terrain sections around the summit fork and retaining walls. Give the nearby stone arch and engraved memorial physical depth, with the fixed glaciated skyline beyond the valley. Share repeatable road and slate textures with the class where practical. Use instancing for cycling fans, ride-clock flag movement and clouds. Release their materials, textures and geometry on exit. ADRs 0021, 0023, 0030, 0034 and 0035 govern rendering and quality. Follow the performance design for two headed simulated-tablet rides, measuring actual submissions after nine seconds of warm-up.

## Passo Gardena (#2124)

The class’s 480 m loop already supplies meadows, cows, larches, hikers, gliders, flags and shelters. A full car-free race needs a peloton, distinct opposing mountain faces and a fixed sequence of bends and rifugi. Join the Selva approach to the 2,121 m saddle in 8.975 km, with 506 m of climbing. Keep GCN’s ten progressive efforts and 20:00 duration.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Selva, 0.08 km | Bike Day riders leave the larch-lined approach with Sassolungo behind the return bend. Real 03, 06 and 14, games 01–02. |
| Barns, 1.44 km | Dark timber hay barns overlook flowered pasture and grazing cattle. Real 01, 07, 12 and 14, games 01 and 03. |
| Sella, 3.18 km | A pale sheer Sella wall rises above the larches on the right. Real 02, 04, 09–11 and 15, games 02–03. |
| Hairpins, 5.43 km | Cyclists ahead climb the next hairpin arm across the meadow. Real 03–04, 06 and 08, games 01–02. |
| Cir, 7.13 km | The Cir needles stand apart on the left as the road turns towards the saddle. Real 05–06 and 12–14, games 03–05. |
| Saddle, 8.76 km | The final bend opens onto the pass-top rifugi, parking and trilingual pass sign. Real 01, 08–09 and 13, games 01, 04 and 05. |

The catalogue supplies the class plan and sampled elevation. CourseRenderer loads the Blender road and a lazy Gardena scene. Place Sella, Cir and Sassolungo separately in world coordinates so a return bend changes which face the rider sees. Model the foreground barns and rifugi, batch larches, and use the Ride One cyclist kit for the nearest Bike Day riders. Bound the number of pedalling riders; place riders on the sampled road, cattle and trees on the same meadow surface drawn beneath them. This addresses rider report #948 about floating props. Use ride time for the peloton, grazing and cloud drift. Release all scene-owned geometry, materials and textures on exit. ADRs 0021, 0023, 0030, 0034 and 0035 apply. Measure submitted frames on the lower road and crowded middle hairpins after nine seconds of warm-up.

## Ghent Six-Day (#2125)

The class recreates a straight every 166 m. It already has a textured pine floor, blue apron, spectators, cabins, trusses and a distance-driven board. The race needs a continuous oval with the other straight always across the infield. The ten-minute, 4.575 km race covers 27 complete laps and part of the next. The measurement line is level. Banking changes the cross-slope and rider lean without adding course climbing.

| Rider viewpoint | Composition and reference |
| --- | --- |
| Boards, 0.014 km | Pine boards, the black measurement line and red sprinter’s line lead into the first bend. Real 03–05, 08 and 10, games 01 and 04. |
| Bank, 0.045 km | The rider and chase camera lean into the steep bend above the blue côte d’azur. Real 04–06, 09 and 11, games 02 and 05. |
| Bars, 0.087 km | Bar tables and spectators fill the infield under trusses, with the opposite stand in sight. Real 01–03, 12–13, games 01 and 03. |
| Board, 0.148 km | The illuminated lap board and brass bell face the home straight above the infield rail. Real 01–03 and 07, games 02 and 04. |
| Madison, 0.537 km | A resting rider drops from the banking to meet a teammate for a Madison change. Real 06–11 and 14–15, games 04–05. |
| Night, 4.422 km | Warm floodlights pick out the packed stands and hoardings on a late six-day lap. Real 01–05 and 12–13, games 01–03. |

The catalogue carries the eleven original workout stages. Bake one compact Kuipke bowl, then sample its periodic centre line and bank angle over the full session. Register the course with the lazy renderer. Lift riders in the outside lanes onto the drawn boards and roll the chase camera through the banking. Keep the advertising rail, spectators, stairs, bar counters and roof trusses fixed in the building. Position each Madison pair on the same banked oval as the rider and coordinate their arms, lanes and pace during a change. Update the board only when the lap changes. Use the shared World music player for an original brass-band race arrangement. The existing Ghent class soundtrack has its own credit. Respect the music preference, race status and teardown. Use the nearest tier for the active riders and batches for repeated fans, furniture and lamps. Follow ADRs 0021, 0023, 0030, 0034 and 0035. Measure actual frame submissions after nine seconds of warm-up on both sampled laps.

### Inside the Kuipke

Model the bowl as one continuous 166 m oval. Start at the centre of the home straight. Follow the original bank angles from 13 to 52 degrees. Keep the finish stripe near the lap counter. A broad red apron eases out of the blue band as the turns rise. A low, clear barrier with a pale handrail separates the track from the lower floor. The boards have staggered end grain and black tyre marks. A red kickboard, printed panels and raised metal rail follow the upper edge.

Break the crowd into groups between radiating aisles. Seats and concrete steps rise with the track. Mark entrances by sector and show the folded yellow seats between people. Keep the bright light over the racing line and leave the spectators against a dark curtain. Set the rectangular overhead truss and its speaker arrays below the cream ceiling tiles. The screen at each end sits over the crowd with red side banners.

Look across workshop partitions, spare wheels, bicycles, cases and work lights on the back straight. Leave the area between the straightaways open to standing groups, bar staff and high tables. Reflections on the counter, tap handles, beer and stacks of cups catch the light. Leave routes through the crowd to the stairs. A marshal stands by the brass bell on a curved support at the home straight.

The screens show the current lap, starting at one. The final 166 m begin at 4,409 m, partway through lap 27. Cue the bell from that distance and animate the swing with ride time. Keep lap data current even with reduced motion. On a Madison team, match the two jerseys and numbers. Ease through the catch with the lower rider’s right hand reaching the left hand of the relief rider. Both riders must keep moving forward as they pass through the change. The rider coming out of the effort climbs away while the other stays low. Use elapsed race time for the exchanges and crowd motion. Pause and resume must reproduce the same pose. Freeze these motions with reduced motion enabled.

Keep the existing ten-minute course, bank samples, camera lean and world music. Both display settings use the same oval and landmarks. Batch repeated geometry, load the Kuipke only for Ghent, and release the geometry, materials and display textures on exit.

## Giza Plateau (#2126)

The class scene repeats a 400 m roadside with a moving camel caravan, mastabas and a recurring Sphinx. Its compact geometry drew praise for running well on low-memory devices in #904. The race catalogue needs the original GCN class and a fixed Plateau Road. Keep its ten intervals and fit the road to 9.4 km. The route panel reads the same centre line as the chase camera. Use the normal race loader and the Blender export under ADRs 0021, 0023, 0030, 0034 and 0035.

| Course section | Reference and construction |
| --- | --- |
| Khafre approach | Real 01–04 and games 01–02 establish the bend, casing cap and warm side light. A low kerb separates sand drifts from darker tyre paths. |
| Khufu | Real 06–08 and game 03 establish near masonry scale. Model the outline in stepped courses and bake chipped blocks and mortar joints into the surface. Keep the long shadow fixed on the sand. |
| Queens’ pyramids | Real 03, 12 and 14 and game 05 inform the smaller ruined profiles, mastabas and dry western horizon. |
| Sphinx and valley temple | Real 10–11, 13 and 15 inform the headdress, weathered face, long paws, stone enclosure and causeway. Game 04 informs visibility from the riding line. |
| Panorama turnout | Real 02, 09 and 12 and games 01 and 03 place saddled dromedaries, a harnessed horse and cart, handlers and visitors behind low barriers. |
| Return toward Cairo | Real 04–06 and 15 inform the low sun, successive bands of development and distant minarets. Game 02 informs atmospheric depth. |

Bake the pyramids and Sphinx in world coordinates so the rider sees different faces through the turns. Separate sand, roadside stone and distant city by scale and contrast. Batch repeated tomb blocks and shaded awnings. Use a small number of articulated animals at the turnout with shared materials and deterministic motion on ride time. Release their graphics resources on exit. Measure the opening and turnout through the simulated ride after nine seconds of warm-up. Compare six HUD captures from the same entry and cadence.

## Glasgow World Championships (#2127)

The class already draws wet tarmac, grey air and short sightlines. Its generic bending street has no identifiable City Chambers or fixed sequence of championship corners. The race takes its sixteen stages from GCN Training’s *VO2 Max Race Simulation*. Fit George Square, the Merchant City grid and their approaches to the 13.1 km race. Restore the fifteen photographs, five game views and their credits from repository history. Real 12 depicts Calgary and informs wet-surface response only.

| View | Construction and references |
| --- | --- |
| Square, 0.08 km | The City Chambers clock tower, three-part frontage, raised statue columns and grass islands orient the opening. Real 05–07 and 14, games 01 and 05. |
| Tenements, 1.38 km | Stack bay windows, cornices, chimney pots and ground-floor shops in blond and red sandstone. Real 02 and 08–11, game 03. |
| Merchant City, 3.54 km | Turn between fixed façades over white stop lines and inset iron covers. Keep corner radii rideable and preserve clear sightlines beyond the bike. Real 08–13, games 03–04. |
| Wellington, 6.18 km | Model the mounted figure on its stone plinth outside the gallery, with the orange cone distinct against the portico. Real 07–08 inform street and statue scale. Games 01 and 04 inform recognition from the saddle. |
| Crowds, 9.24 km | Umbrella canopies, rain jackets and rainbow bands line the barriers. Vary spectator pose, fabric and spacing as in Caribana. Real 01–04 and 12, game 02. |
| Finish, 12.98 km | Return to the square and face the City Chambers clock and towers over the finish gantry. Real 05–07 and 14–15, games 01 and 05. |

Register the physical course in the race loader and use the same sampled centre line for route progress, grade and the chase camera. Batch the streets in view, reuse façade materials, and bake recessed-window shading. Use cheap wet reflections, a bounded rain and spray buffer, and shared umbrella geometry on both graphics backends. The ride clock holds animation on pause. Release geometry, materials, textures and listeners on leaving the race. Apply ADRs 0021, 0023, 0030, 0034 and 0035 and measure submitted frames at the opening and busy crowd section after nine seconds of warm-up.

## Glastonbury Fields (#2128)

The original festival world supplies the panel trackway, wet shoulders, tents, flags, stalls, Pyramid Stage, Ribbon Tower and Tor. Give the authored 10.515 km loop a common physical centreline for the rider, elevation, signage and scenery. Bind the original 35-stage Sprint to the Music programme to this map in the catalogue. Use the existing race HUD and progression.

Start on the Pyramid field at 58 m. Follow metal and plastic panels uphill to the 88 m campsite, descend between hedges to West Holts and the Other Stage, pass the Arcadia spider, then climb to 99 m at the Park’s Ribbon Tower. Return through the evening stalls to the original line and the lit Pyramid Stage. Preserve worn joints and drainage between panels. Build the stage silhouette from its triangular roof, open truss and two screens. Keep the Tor and tower fixed behind the fields. Cluster differently coloured dome tents on slopes and alternate food trailers, fence panels, bins and signposts beside the route.

Render nearby flags and spectators from deterministic instance buffers. Use ride time for cloth and crowd motion, including pause and resume. Bake stage trusses, stall fittings and lamp colour into static sections. Use pooled bulbs for evening strings and keep the screens visible on Low. Dispose buffers and materials on exit. Review the six matched normal-entry views and measure rollout and finish crowd at 1024 × 768, DPR 1, 4× CPU throttle.

[pyramid](../../../mocks/pages/race/glastonbury-pyramid.html) · [camp](../../../mocks/pages/race/glastonbury-camp.html) · [west-holts](../../../mocks/pages/race/glastonbury-west-holts.html) · [arcadia](../../../mocks/pages/race/glastonbury-arcadia.html) · [ribbon](../../../mocks/pages/race/glastonbury-ribbon.html) · [lights](../../../mocks/pages/race/glastonbury-lights.html)

## Golden Gate Park (#2129)

JFK Drive starts east at the Conservatory of Flowers. The normal Map Select entry uses the original 17-stage class and existing progress rules. Share the course centreline between the rider, race preview, park grade and camera. Take the promenade west and descend from 72 m to 6 m over 6.375 km. Keep skaters, runners and walkers on their side of the car-free promenade.

The glasshouse has a white ribbed dome and glazed wings behind the palms. Blue Heron Lake (formerly Stow Lake) has rough stone arches and green water. Spreckels Lake has cypress on the far shore, model sails and ducks. The fenced bison meadow is sandy, with the dark shoulder hump and lowered grazing heads recognisable at road speed. Beyond it the four pale sails of the Dutch Windmill stand above Queen Wilhelmina’s flower beds. The Great Highway marks the final transition to coastal grasses and Pacific breakers. The Dutch Windmill has a rounded wooden tower with cedar shingles. Keep the angular Murphy tower in reference photographs 03 and 06 out of this view.

Draw fog between successive wooded layers. Instance hand-shaped cypress and peeling eucalyptus alongside the existing promenade furniture. Keep the bison and boats anchored to their paddock and lake and drive animation from the ride clock. Keep sightlines through the bends on Low. Dispose shared assets and textures on exit. Verify the six rider views, pause/resume, the mapped class and two headed one-minute Low/WebGL 2 tablet runs.

### Spring on the promenade

Use a spring Saturday with a thin marine layer. White glazing, a striped line of flower beds and date palms draw the eye around the first bend. Shape the Conservatory as a vaulted timber and glass structure with a clerestory, narrow dormers, cresting and a planted valley below. Give the lawns an opening for the stairway and place the floral clock on the east bank. Leave a gap between the palms in the view from the road. Farther along, set the painted piano, yellow chairs and skating area back from the kerb. Break the eucalyptus canopy at Rainbow Falls.

Leave the car-free eastern section free of centre stripes. Mark the western bends with a painted buffer and give pedestrians white crossings with tactile ends. Keep the kerb continuous except at ramps. Place walkers and skaters on separate lines inside each path. Set furniture, foliage and the bases of the acorn lamps beyond the walking line. Turn skaters gradually with their direction of travel. Use motion derived from elapsed race time so pause, seek and resume reproduce the same pose.

Open the view over Blue Heron Lake at 1,680 m. The south bridge has two squat arches with exposed brick soffits, a rough stone parapet and a central date tablet. Carry both ends to land. The red posts of the octagonal pavilion stand behind a pale balustrade. Pedal boats have their own clear patch of green water. At 3,040 m, look across the concrete rim of Spreckels Lake to model yachts with tall mainsails and smaller jibs. Set the clubhouse back among the cypress. On both lakes, base the boats and their wakes on the water level of the basin, independent of the slope of JFK Drive.

Hold a gap through the trees at 4,020 m. Separate the public path from the sandy meadow with a low timber barrier and a second wire fence. Set individual animals at the height of the grass. Shape the shoulder, dark beard, swept horns, haunches and split hooves so a bison reads in silhouette. A grazing animal lowers its muzzle towards the grass, with an occasional glance towards the road.

At 5,550 m, follow the tulip beds to the shingled North Windmill. Mount the four white lattice sails on a projecting shaft ahead of the braced gallery. Beyond the park, line the approach to the Great Highway with wind-shaped trees. Show the upper windows and pale columns of the Beach Chalet, the sea wall steps, sand, breaking surf and offshore rocks. Keep a continuous strip of road beneath the tyres through the final bend.

Use the existing course samples, stages and controls. Ease the chase camera up at the lakes and into the turn by the sea, holding the rider in the central part of the view. Keep an aligned follow camera with reduced motion. The Blender scene supplies the terrain and buildings. Batch static scenery in sections, load only local art when this race is selected and release it when leaving. Keep the same subjects on Low and High.

[conservatory](../../../mocks/pages/race/goldengate-conservatory.html) · [stow](../../../mocks/pages/race/goldengate-stow.html) · [spreckels](../../../mocks/pages/race/goldengate-spreckels.html) · [paddock](../../../mocks/pages/race/goldengate-paddock.html) · [mill](../../../mocks/pages/race/goldengate-mill.html) · [beach](../../../mocks/pages/race/goldengate-beach.html)

## Grand Canyon South Rim (#2130)

Map Select binds Desert View Drive to the 32-stage VO2 Max Booster programme. The 13.425 km centreline gives the rider, course panel and chase camera the same physical grade. Ride east through ponderosas and pinyon-juniper. Open the treeline for Grandview, Moran, Lipan and Navajo Points. Place the Watchtower and its round observation building at Desert View, visible before reaching the finish.

Model the rim as a pale overhanging limestone cap, followed by alternating stair-step benches and steep bands with original weathered strata. Cut tributary ravines through these layers. Keep the Colorado River far below in the eastern overlooks. Give individual temples and buttes distinct profiles against successive hazed ridges. Bake light from the west and darker recesses on the eastern faces. Build the mortared terraces, tubular rails, visitor groups and parked cars at the turnouts. Share geometry across the pines and keep the forest on the inland side of each open view.

Move a shuttle and passing cloud shadows from the ride clock. Batch repeated props by course section, retain the distant canyon skyline on Low and release the buffers and materials on exit. Verify six matched rider views, pause and resume, original stage fidelity, and two one-minute headed tablet samples.

Compare the [South Rim photographs](../../../worlds/grandcanyon/scenery/README.md) with the six rider views. Give the wooded stop in the west a parked Orange Route bus. The separate shuttle at Navajo Point follows a paved loop, facing in its direction of travel as it turns. Frame the change from tall ponderosas to shorter twisted junipers with yellow centre lines, irregular stone walls and a break at each viewpoint. Keep the forecourt open around the Watchtower and the amphitheater visible beside its low observation room.

Move the bus doors, map, raven, hawk, phone and ranger’s arm with ride time. Limit each animation to its own approach. Use the same ride time for the turning shuttle and the moving cloud shadows. Give the raven a wedge-shaped tail and sharply folding wings. Let the hawk bank on broad wings so its red tail crosses the darker canyon wall. Leave the pale water at Hance Rapid distinct from the green bend around Unkar Delta. Keep the temple, river bend and Watchtower near the centre of the frame on approach.

[forest](../../../mocks/pages/race/grandcanyon-forest.html) · [grandview](../../../mocks/pages/race/grandcanyon-grandview.html) · [moran](../../../mocks/pages/race/grandcanyon-moran.html) · [lipan](../../../mocks/pages/race/grandcanyon-lipan.html) · [navajo](../../../mocks/pages/race/grandcanyon-navajo.html) · [tower](../../../mocks/pages/race/grandcanyon-tower.html)

## Col du Granit (#2131)

The existing catalogue unlocks Col du Granit after three stars on Dolomites. Keep its existing course key, 16.1 km physical distance, 1,240 m climbing and 17-stage 30:00 race plan. The course file already drives the rider, clock and grade. Preserve its stage boundaries and elevation while shaping the horizontal road into stacked turns.

Build a shadowed granite face with sloping joints and a broken crest. Baked first light picks out the distant ridges. Place short battered stone retaining walls below the upper branches of the road and parapets over the drop. Bornes display sampled altitude and the next kilometre’s grade. Worn rider names, patched tarmac, red-white posts and drainage paths give scale. Replace the lower larches progressively with scree, boulders and isolated late snow. Run shallow meltwater from the gullies and let thin mist drift on the ride clock. The saddle opens to a cairn, refuge and col sign.

Keep distant peaks visible on Low. Batch walls, posts, branches and road lettering by section. Release the course materials and animated water on exit. Verify entry with the earned unlock, six comparable rider views, pause/resume and the two headed tablet samples.

[forest](../../../mocks/pages/race/granite-forest.html) · [hairpins](../../../mocks/pages/race/granite-hairpins.html) · [face](../../../mocks/pages/race/granite-face.html) · [gully](../../../mocks/pages/race/granite-gully.html) · [parapet](../../../mocks/pages/race/granite-parapet.html) · [saddle](../../../mocks/pages/race/granite-saddle.html)

### Great Ocean Road (#2132)

L1 Race, L2-064–066 and L2-159–160 apply to the Map Select → Race Setup → Ride journey. The world brief and reference photographs already exist. The baseline lacks a catalogue entry and an authored ride through the ten landmarks. Restore the 14 stages of *Hold Your Intensity*, including its video offset, before attaching the baked route. The scenic route compresses distances between Eastern View and the Port Campbell coast to 8.45 km. Existing race progress, controls, resistance and HUD remain authoritative.

- At 0.08 km the timber lintel of the Memorial Arch spans both lanes. The cut bank, guardrail and coastal road at 1.67 km follow real 01–05, with close road furniture scaled against game 01. Yellow centrelines follow the issue brief. Apollo Bay signs and settlement proportions use real 11–12.
- At 3.12 km turn inland under Otway eucalypts and broad tree ferns. Use real 03, 13–14 for tree height and wind exposure and game 04 for sightlines through vegetation. On leaving the forest the banksia, tussocks and stunted heath open the sea horizon.
- At 5.05 km look across separated, individually shaped limestone stacks. At 6.55 km a sheltered crescent of sand lies between the gorge walls. At 8.24 km the surviving span of London Bridge stands offshore. Real 06–10 and 15 establish rock proportions, erosion, negative space and the relation of cliff edge to surf. Games 02–03 and 05 establish readable landmarks beside a moving cyclist. The #2132 thread contains no earlier rider comments.
- The catalogue provides the course key to the lazy world renderer. Share materials and merge static clifftop geometry by road section. Give fixed stacks a longer visibility range than roadside scrub. Reuse water and spray geometry, advance crests and cloud light from the ride clock and release owned textures, materials and meshes when the ride ends.
- Capture six matched 1024 × 768 views with the HUD. Measure two headed Chromium low/WebGL2 rides with 4× CPU, DPR 1, 9 s warm-up and 60 s of moving frames on the opening bends and the approach to the stacks. Record distance, frame submission, average FPS, p95, longest frame and peak draw calls beside the Caribana comparison. ADRs 0021, 0023, 0030 and 0034–0035 govern fallback rendering and measurement.

Use the [coastal photographs and field sections](../../../worlds/greatocean/SOURCES.md#rider-view-study) for these rider views. Keep the chase camera and race line fixed. Differences in the height of the stack crowns and the dark notches at the waterline should be apparent on Low.

- Eastern View and Wye River. Set paired heavy timbers into battered stone piers with metal fixings. Hang the road name across the gap under the upper beam. At Wye, lead the eye along a rock cutting to a café verandah on the uphill side. Across the road the estuary curves through wet sand towards breaking waves.
- Otways. Layer high eucalypt crowns over pale branching trunks and flared roots. Set smaller ferns at the road edge, with bent fronds reaching towards the shoulder. Keep the riding surface free.
- Shipwreck Coast. Build the limestone in ledges above a dark wet foot. Break up the rims with joints and weathered projections, leaving a strip of vegetation on sheltered tops. Carry a tapered beach into the head of Loch Ard Gorge. Keep the tunnel under London Bridge open and separate from the mainland.
- Roadside detail. Grade each parking bay into the uphill bank. Align the timber viewing decks with the shoulder and brace them back to the cliff face. Leave an opening in the guardrail at each entrance. Keep the sight line past the people on the deck to the surf below.
- Surf. Keep the source of each burst on the rocks. Advance a breaker, lift the tips and let the spray fall away on the ride clock. Express the displacement in metres across differently scaled mesh chunks. Drive the reported height from the same movement as the visible burst.
- On the approach to Loch Ard Gorge, keep a small group of short-tailed shearwaters above the inlet and away from the rider. Stagger their paths and wingbeats. Align the body with the direction of flight and bank towards the inside of the turn. Freeze the flock in a glide for reduced motion.

### Haleakalā (#2133)

Map Select and Race Setup already open the baked Haleakalā course. Preserve its eleven stages, 15.75 km centre line, 923 m climb, earned progress, three-second class video offset and existing course key. The road, native beach park, ranch homesteads, jacaranda avenues, silversword colonies, summit shelter, crater cones and Science City buildings already ship. Refine surfaces, motion and distant detail within the lazy renderer. All work traces to L1 Race, L2-064–066 and L2-159–160.

- Pāʻia and Kula use real 07–09 for coastline, canopy, animals and pasture. The camera must show a transition from sea level to planted slope. The ranch fences and vegetation use the actual terrain height; GitHub #948 describes floating vegetation and roadside objects in the older repeating world.
- The cloud belt uses real 03–04, 06 and 15. Distinguish moving low cloud from the fixed island silhouettes. Upper switchbacks follow real 10–12 and game 03, with yellow paint and reflector posts. Preserve the original continuous road.
- Real 01–02 show the difference between the broad basal silversword rosette and its flowering stalk. Real 05–06 establish the white observatory drum, dome openings and solar tower. Real 10 and 12–15 define the broad crater walls, distinct cinder cones and sparse vegetation. Games 01–05 inform silhouette, hazard-free road position and readable depth at riding speed.
- Keep static geometry merged by section. Drive cloud movement and ranch motion from ride time and freeze both on pause. Bound repeated plants and release route-owned buffers, textures and materials on exit. Use the six rider-height mock positions, HUD visible, for a paired comparison with Caribana. Benchmark Pāʻia and the upper silversword section with Chromium low/WebGL2, DPR 1, 1024 × 768, 4× CPU throttle, nine seconds of warm-up and 60 seconds of actual submitted frames as required by ADRs 0021, 0023, 0030 and 0034–0035.

### Han River Parks, Seoul · L2-2134

#### An evening ride from Yeouido

At 80 m frame the tethered Seoul balloon against the diagonal red braces of Parc1. Along the park, leave a gap between the low picnic shelters and the green bicycle racks for a view of the floating stage. Carry the low twin hulls and windows of the Hangang Bus between illuminated piers. At 4,620 m the warm lower crossing and brighter upper deck recede diagonally. Banpo's nozzles stay attached as the arcs change height in sequence. A light marks the tip of the distant Namsan antenna. Close with small boats off the stepped promenade.

Author the silhouettes, window bands, waterline lights and moving parts as separate Blender meshes. Give each moving assembly a local origin or deform its vertices in the Han River shader. Drive the poses from the ride clock, including the wave through the jets and their broken reflections, so pause holds a complete frame and reduced motion selects a stable pose. Keep the existing landmark projections for the two tablet framing tests. Use the Low scene with the full bicycle in frame for both catalogue crops.

#### Route and lighting

Model the broad Han as a continuous water surface. Keep the 63 Building’s gold taper, paired red Parc1 frames and the IFC slabs on the far bank. Place N Seoul Tower on a separate Namsan ridge. Real 05 and 12–14 establish their relative silhouettes. Real 04 shows the Hàn River in Vietnam and informs only the light reflected on water. Game 01, 03 and 05 set their riding scale behind the cycleway.

The path dips below the lit concrete bridge deck and passes its fountain face on a bend. Preserve clearance under the deck. Alternate warm pier lights and cool fascia lights, reflected in narrow broken streaks. Model Banpo’s jets as shared curved ribbons with ride-clock colour and flow. Real 02–03 and 08–09 show the arc spacing and the open space between piers. Game 04 guides the approaching sightline.

Use yellow centre lines, worn stencils, path lamps, stepped grass banks, picnickers and green rental frames at the park and promenade. Real 01, 06–07, 10–11 and 15 guide these near-field details. Game 02 informs passing distance. Batch static geometry in road sections. Reuse geometry for evening riders and hold all movement on pause. Dispose textures, materials and moving instances when leaving the race.

Review the Yeouido, park, piers, Banpo, Namsan and promenade mocks in the race mock directory. Capture those positions from the normal saddle camera and measure the park and fountain sections with the low-tier tablet fixture.

### Hardknott Pass · L2-2135

The original World Ride loops its verge every 400 m. Preserve its sign artwork, bracken, scree and fell colour where possible and give the race a continuous 10.3 km centreline. Start on the Eskdale side, climb past Mediobogdum and the upper ramps, then cross the watershed towards the Duddon. Real 01–04, 07 and 11–13 establish the road section, upland contours and valley relationships. Game 02 informs how far the next turn remains visible.

Put the warning signs and cattle grid at the foot. Real 08–09 show the roadside boards in context. Keep grass discontinuous down the centre of the damp, narrow tarmac. Carry dry-stone walls on the bank outside the turn, retaining the existing clear road through sharp hairpins. Real 05–06 and 10 inform these wall and bend profiles. Model the fort as low, rectangular stone enclosures with gate gaps on a fixed spur. A meandering Esk, enclosed fields, scattered farms and the summit ridge give the turns a fixed frame of reference. Real 14 supplies a neighbouring beck and bridge study, real 15 a local rock study.

Give Herdwicks stocky grey bodies, white faces and distinct grazing and walking poses. Apply the ride clock to sheep movement, thin strips of mist and broad breaks in the light. Games 01 and 03 inform silhouette and visibility in mist, game 04 the grass texture scale and game 05 the legibility of grade and road markings. Batch stone courses, grass, sheep and scree. Cull roadside detail by distance. Compare the sign, Eskdale, fort, Herdwick verge, upper hairpin and summit approaches with the six race mocks and measure the two tablet sections.

#### Over the cattle grid

Use a damp autumn afternoon for the western approach. The [reference photographs](../../../worlds/hardknott/README.md#from-eskdale-to-the-duddon) distinguish the K6 kiosk and limewashed farm from the stone bridge and gated grid farther up the road. Place the signs to the left on the way up. Expose the dry-stone walls above the turf and vary the width of the grit at the tarmac edge. Keep a pair of worn wheel tracks through the patched surface. Let the lane widen at the bends. The grade, centreline and workout stay fixed.

Mediobogdum occupies a scaled-down spur above Eskdale. Leave grass between the low rooms and put the bath block beyond the enclosing wall. Keep the gates open. At 5.28 km a crossing ewe should already be on its way to the opposite bank. Drive the crossing from the rider’s progress and the gait from the ride clock. Keep at least four metres between the centre of the lane and the ewe as the bike passes. Hold the ewe on the far verge in reduced motion. Stop the grazing, gait and cloud movement on pause.

At the upper hairpin, frame the repaired strip of tarmac, rusty bracken, outcrop and roadside camera. Paint the riders’ encouragement on the last approach to the cairn. The road crests around 7.89 km. The 9.86 km comparison looks into the Duddon on the descent. Keep the lower fields, the meanders and the dark slopes in separate planes. At both detail levels follow the bike through the tightest turns without moving the rear tyre under the route panel.

### Havana Malecón · L2-2136

Map Select supplies the Malecón race and the historic 30 Sec On, 2 Min Off workout. The world library currently loads HavanaStreet through its street registry. Preserve the original class art, including the portales, fishing lines, drivers, finned taxis, El Morro and the shaded balconies documented in the Havana screenshot history. The ride remains usable offline. Release the loaded scenery, shared geometry, maps and animated instances on departure.

For the tablet, adapt Caribana’s batching of street sections and keep fixed landmarks apart from the close traffic and spray. Place Hotel Nacional above Vedado and leave El Morro across the water near the eastern end. Give each its own recognisable outline. Real 04, 07, 09–10 and 15 guide headland scale and positioning. Games 01 and 05 guide their visibility at speed.

Reference photos 01, 03 and 11–14 guide the car profiles, deep arcades, railings and pastel façades. Compress repeated window detail in distant blocks and keep the existing modelled cornices and open colonnades nearby. Real 02, 04–08 and 15 distinguish a rising crest, over-wall spray and water sheeting down to the road. Read the low late light from real 06 and 08. Games 02–04 guide colour, clearance and the approach to the denser façades.

Capture Vedado, Hotel Nacional, the portales, the breakers, the promenade musicians and the harbour mouth from the normal saddle with the race HUD. Measure submitted frames after nine seconds of warm-up with the simulated bike on Low/WebGL 2 at 1024 × 768, DPR 1 and 4× CPU.

Havana’s original 400 m class street remains available on the higher tiers. The Low course follows the complete avenue by distance. Its offline bake renders sixteen original façades orthographically and flattens the existing taxi, rickshaw, street vendor, bus stop, musicians, domino players and fortress models. The fixed hotel has windows on both ends of its towers. The chase camera keeps the original Havana street’s 5.5 m following distance. The two seaward stretches open the view gradually towards the surf and performers.

### Hoover Dam · L2-2137

Map Select currently has no Hoover Dam race entry. The class registry resolves HooverStreet through the world library and draws a short repeating crest. Issue #940 described the earlier generic road. Preserve the subsequent class’s bronze figures, square Deco lamps, intake towers and bridge silhouette. Restore the historical GCN workout with its three-second video cue. Use the catalogue’s elevation profile and the same physical distance in the map, HUD and road. ADRs 0021, 0023, 0030, 0034 and 0035 govern loading, rendering and tier selection.

Place the dam and bypass at fixed positions. The approach road curves towards them from above so that the downstream arch is visible between dark volcanic abutments. The convex side of the dam drops to the Colorado, the concave side holds back Lake Mead. The tower drums, ribs, upper glazing and bridges remain distinct on Low. The plaza’s seated figures, clocks and light standards give a human scale. The long shore road carries the white mineral band continuously around headlands. Keep barriers solid around the drop and vary the rocky verge density on the approaches.

Real 03–06 establish the cut heights and approach signs. Games 01–04 guide their sightlines from rider height. Real 07–10 and 12–14 locate the crest, bypass bridge, downstream river and upstream towers. Use real 11 for the silhouettes only, since the ride takes place in bright daytime. Real 02 and 15 guide the architectural details and plaza. Real 01 is Davis Dam and supplies a comparison for low road furniture only. Real 13 and game 05 guide water-level contrast with the adjoining rock. Retain the credits in the world folder.

Use the [old highway and Lake Mead photographs](../../../worlds/hoover/scenery/README.md) to distinguish the rough volcanic cuts above the road from the rubbed stone copings alongside it. Keep the shadowed Colorado visible between the paired bridge ribs. Separate the two square blue clocks from the downstream rectangular towers and leave space to read the upper glazing. At the plaza, put a star chart beneath the flag and keep the two upturned pairs of bronze wings visible against open sky.

Carry the mineral stain across the reservoir headlands at a common elevation and leave the flat dark cap of Fortification Hill above the sternwheeler. Attach the wheel to the moving stern, vary the ram’s stance with the turn of its head and let the raven glide between slow wingbeats. Use the ride clock and keep each new movement within the same view when paused.

Merge static near scenery into track sections; keep the remote bridge, cliffs and towers independent of the foreground visibility window. The tablet shares materials and instances, uses baked occlusion and runs a small heat shimmer on the ride clock. Release each loaded geometry, texture and instance when the rider leaves. Capture the six mock positions from a simulated solo ride and measure both the opening and busiest crest section on Low/WebGL 2 at 1024 × 768, DPR 1, 4× CPU, following the performance budget design.

The authoring file builds a 380 m crest from sections of a 276 m radius arc. Its taper extends down to the powerhouse level. The bypass spans the actual downstream channel and remains visible through the opening in the western shoulder. A generated volcanic breccia texture and a separate generated Boulder Basin panorama are original game art. The mineral strand, road cuts, spandrel supports, tower ribs, clocks and terrace are geometry or original class artwork. The mounted camera uses the desert class’s longer haze range so the pale concrete reads against the dark volcanic abutments.

### Ibiza Sunset Strip · L2-2138

Map Select already lists Ibiza, independent of the class screen. The catalogue resolves `ibiza-sunset-strip` to `ibiza`, which loads the native course, the cyclist kit and CourseRenderer through the world library. Keep the existing ground, track and elevation samples, both roadside signs, palm silhouettes and final approach into the photographed sunset. The earlier captures and the frame-budget history remain under screenshots/courses/ibiza. The rider’s #919 comparison is the baseline.

Retain the shared static batches for distant people, club architecture and boats. Give nearby terrace dancers different joint poses at the same beat with stable phase offsets. Animate anchored hulls, line and bulbs together using bounded meshes and ride time. Keep the DJ beam root at the booth and move its far end. The passing Caló des Moro shore gains rough limestone, shallow surf, a low coping and slate joints in the promenade. Distinct cloth awnings, soft cushions and low terrace furniture break up the backlit white buildings. Release the Ibiza-only geometry, materials and textures on departure under ADRs 0021, 0023, 0030, 0034 and 0035.

Real 01, 04, 09–11 and 15 inform the horizon, Conillera’s low profile and water colour. Real 02–03, 05–07 and 12–14 supply the dimensions, awning shadows, wall heights and crowd placement along the club fronts. Real 08 and 14 guide cove geometry. Games 01–03 guide coastal sightlines; games 04 and 05 guide sign, crowd and beam clearance at speed. The six 1024 × 768 rider captures cover the grid, first letters, cove, DJ, final club strip and Conillera. Compare against the original at identical physical distance. The two moving Low/WebGL 2 rides use 4× CPU, DPR 1 and nine seconds of warm-up.
### Iceland Ring Road · #2139

The world registry describes Route 1 and supplies its original stage grades. The previous renderer gives Iceland a warm horizon and dark earth. Its historical class defines nineteen stages over 30 minutes at 80 rpm. Restore that plan to the race catalogue, keep the video at offset zero, and use an authored course in the lazy world library (ADRs 0021, 0023, 0030, 0034 and 0035). The compact 12 km route follows the landmarks in geographic order.

| Road section | Rider sightline and craft | Reference files |
| --- | --- | --- |
| Western approach and falls | Yellow roadside markers with one reflector on the right and two on the left lead to white farm buildings with red roofs. Seljalandsfoss has a thin separated jet beneath an overhang. Skógafoss is a broad curtain against a flat basalt lip. Follow the water from the crest to the plunge pool, with broken spray at the foot and a stair on the opposite bank. | Real 01, 03, 05, 06 and 13. Games 01 and 03. |
| Vík and Eldhraun | White breakers on black sand and the uneven profiles of Reynisdrangar give way to irregular moss caps. Break the lava silhouette with low lobes and reserve surface grain for the near road. | Real 07–09 and 14. Games 02 and 05. |
| River and lagoon | An open steel bridge tapers with the road. Hazard boards mark the entrance, with gravel bars visible through the rails. Model the glacier tongue between darker valley sides and put its crevasses into baked colour. Stocky horses lower their heads to graze among the sheep. Necks pivot from the withers and point down in reduced motion. Pale blue bergs drift in front of the glacier as the low sun casts long shadows. Adjacent bergs rise on different swells, freeze on pause and continue from the held position on resume. | Real 02, 04, 10–12 and 15. Games 01 and 04. |

As in Caribana, fix the distant landmark in world space and concentrate geometry in the moving foreground. Isolate the water, grazing and iceberg materials to this course. The course owns their disposal with the route. Retain silhouettes on Low and share each motion across batched geometry. Test Map Select → Race Setup → Ride with fixtures, including pause and resume. Photograph the same six chainages before and after. Measure the opening and lagoon per the performance design with two 60-second submitted-frame samples after nine seconds of warm-up.

The baked route ascends 91 m. Each stage contributes its original time and cadence to its road length. A common grade increment per resistance level and a small background rise account for the climbing and the 21 m net elevation gain. The headlands, outlets and water sit at fixed positions. Lake ice floats on the common 45.8 m lagoon surface. The distant ice-cap plate is original generated artwork, with translucent edges fading into the modeled terrain. The terminal tongue, basalt strata, fractured bergs, two waterfall profiles, surf, farm buildings and livestock are original meshes. The basalt-grain and moss channels come from the repeatable bake in `tools/blender/iceland_surface.py`.
### Independence Pass · #2140

Restore the historical 35-minute GCN workout and its ordinary unlock behaviour in the race catalogue. Compile the 15.2 km road and its elevation profile into the native Blender course and load it only for this map (ADRs 0021, 0023, 0030, 0034 and 0035). The west approach climbs from 2,790 m to the 3,687 m divide. Across the eastern sightline Twin Lakes remains below the rider. The course finishes at the sign.

| Section | Low-tier geometry and sightline | References |
| --- | --- | --- |
| Lower Highway 82 and river | Break the crowns into gold and green patches, leaving the dark branch forks and white trunks readable. Frame the river between boulders and open the road edge at the cascade. | Real 02, 09, 13 and 14. Games 03 and 05. |
| Mining meadow and treeline | Cabin wall logs terminate at the corners. Vary collapsed, stripped and roofed structures. Narrow the spruce silhouettes with altitude before the tundra opens. | Real 05, 06, 08, 11 and 14. Games 02 and 04. |
| Exposed summit approach | Smooth descending sightlines across tight folds, galvanised rails, thawing snow and rough scree. Keep the sign’s brown silhouette and pale lower panel legible. Anchor the two blue lakes and snow-streaked Sawatch skyline to the valley. | Real 01, 03–05, 07, 08, 10, 12 and 15. Games 01, 02 and 04. |

Caribana’s fixed skyline and detailed moving foreground guide the distribution of GPU work. The river and near leaves share bounded materials owned by the scene. Keep the summit lettering legible on Low without changing the HUD. Verify six positions through the simulated bike. Compare the opening and busiest summit approach on Low/WebGL2 with nine seconds of warm-up and a moving one-minute sample per section.

The tree atlas and distant Sawatch range use original generated artwork. The native geometry places the trees, boulders, log cabins, guardrail, summit board and two lake surfaces. The summit board has a separately drawn face so its elevation lettering survives tablet scaling. At the overlook the chase camera swings around the cyclist toward the lakes and eases back onto Highway 82.

#### Aspen shade and the Roaring Fork

Alternate cool shade, scarred white bark and pockets of direct light on the lower road. Place forked trunks and leaf litter between the edge stripe and the taller crowns. Leave the centre open for the rider. The channel on the right needs a break in its tree line so the rider can see stepped rock, downstream foam, a timber crossing and a dark spruce bank. Use a bounded set of drifting leaves and foam patches in the Independence Pass scene, driven by elapsed ride time. Report the height and stream position of actual rendered instances to the existing Low WebGL2 test fixture. Keep all other courses outside this update.

Allow clearance for both crossed tree faces at their full wind deflection, even at the outer white lines. Test the exported terrain on both sides of each tight bend. At the overlook, keep the turn below 0.8 degrees per quarter metre and the rear wheel out of the route panel in both motion modes.

#### The ghost town and the first exposed bends

Set the log buildings above the cut bank with daylight between them. Keep their hillside dark enough to see the corrugated tin roof edges. A ruined wall, timber bracing, interpretive panel and mill remains follow the creek. Near the upper bend, use warmer scree below the conifers and a gravel shoulder. Join the metal rail across successive posts on the drop side. Check both roads against the tyre, the jersey and the chase camera. Use one bird with a heavy bill, tapered tail and articulated primaries and small clusters of flexible grass at the verge.

#### Twin Lakes to the Continental Divide

A saddle between the two lakes separates the sunlit shore from the darker eastern basin. Slide broken reflections over the water with the ride clock. Give the camera time to settle before the road turns away from the lake, keeping the rear tyre above the race controls. At the crest place a freestanding sign in the gravel pullout, tapering from dark brown to cream above stone footings. Face the sign toward approaching riders, clear of steel barriers. Leave the water in view between the weathered rails. Add a turquoise touring bike, paired panniers, warm seed heads and a band of old snow under the peaks. The lakes and the pullout are compressed for the ride.

### Isle of Man Mountain Course · #2141

Trace the existing Isle of Man registry entry into the race catalogue and its lazy native course (ADRs 0021, 0023, 0030, 0034 and 0035). Restore *Full Gas Sprints*, including the three-second video offset. The condensed A18 covers 8.133 km with its stage distances proportional to target cadence and time. The lower lanes climb toward the Bungalow before the descent to Creg-ny-Baa.

| Section | Rider-height treatment | References |
| --- | --- | --- |
| Lower road and Snaefell | Model rough limestone boundaries close to the white-dashed two-lane road. Open the banks to a smooth grassy summit with summit masts. An original heather surface and distant sea occupy separate depth layers. | Real 03, 06, 09–10, 14–15. Games 01, 04 and 05. |
| Bungalow | Thread the rails obliquely through the tarmac. A red and cream electric tram runs along its own track under catenary poles. Keep the two long staircases, black sponsor fascia and open underside of the bridge recognizable at speed. | Real 02, 04–05, 10, 12–13 and 15. Games 02 and 03. |
| Creg-ny-Baa and descent | Put the white hotel and grandstand on the outside of the curve. Alternating kerb blocks, wrapped straw, watching spectators and orange marshals read before the corner. Round shoulders show sheep and a sea horizon under broad moving cloud shadows. | Real 01, 07–09, 11 and 14. Games 01, 03–05. |

Use the fixed skyline and batched crowd approach from Caribana. Keep the rails, stairs, pub windows and marshals legible on Low. Release the textures, shared materials and tram geometry when the course leaves the screen. Test the ordinary rider entry, pause and resume through the fixture bike. Compare matching photos and measure two submitted one-minute samples after nine seconds of warm-up.

The native scene models the slate courses, low hawthorn and ash, sheep, Snaefell summit masts, catenary, railway buildings, stair treads, Creg-ny-Baa windows and spectator stand. The train, marshal flag and illumination follow the ride clock. The changing cloud light uses an original generated Manx panorama. Crossing poles stand clear of the carriageway. White dashes share a continuous surface with the asphalt so depth precision on Low preserves the paint.

#### From the low hedges to the Irish Sea

Use the [Mountain Course photo study](../../../worlds/isleofman/README.md#the-road-over-snaefell) for scale and aspect. This is a closed-road cycling event on a compressed A18. Preserve the course profile, cadence, sprint timing and three-second video offset. Show gorse above leaning walls, rushes in wet pockets, grassy cuttings, gaps for gates and reflective posts. Let the two masts and rail cut pick out Snaefell against the sky. Shift cloud shadows through world space so separate slopes catch the light in turn.

Place the mountain line on a diagonal. Two pairs of rails sit flush with the tarmac. Continue the brake rails outside the crossing. Both wires follow their tracks. Give the car a raised vented roof, two braced collectors, divided timber windows, steps and inset bogies. Use a repeatable approach, platform stop and departure driven by ride time. Keep the ends of the carriage away from the race even at the nearest point. The railing and footbridge stairs must stay legible against the hill.

Keep Kate’s Cottage tight to the approach with white gable, green shelter and orange marshals. Let the twin gables, broad balcony and side windows of Creg-ny-Baa Hotel read on entry and exit. Leave a gap between the road and the stepped crowd. Set the flag in the marshal’s raised hand. Make the stakes, kerb and wrapped bales follow the grade through the corner. Let hedges and fields step down to the sea beyond the low shoulder.

Ease each camera turn out before the rider reaches the subject. Keep the tyre clear of the profile strip at both detail levels and leave the chase view alone with reduced motion. Restore the same poses on seeking back, hide the moving groups out of sight and release their geometry and textures on leaving the race.

### Iten, Kenya · #2142

The existing world registry entry describes the red-dirt training road. Map Select also needs the original GCN workout published in the API catalogue. Its 14 stages of *40 Minute HIIT* cover 17.86 km in 40:00 with a two-second video offset. The Race journey enters a lazy native course through the course registry (ADRs 0021, 0023, 0030, 0034 and 0035). The rider and HUD share the sampled elevation. The off-network world uses local geometry and artwork.

| Rider view | Construction and reference |
| --- | --- |
| Murram and runners | Two worn wheel paths reveal red laterite under the loose surface. Runner groups wear different kit and stride out of phase on the verge. The broken acacia crowns give way to candelabra euphorbia. Real 01–05 and 08, games 01–02 and 04. |
| Farms and Kamariny Stadium | Fence wires follow timber posts between maize, pasture and tea plots. Cattle and goats cluster with their herders. The dirt oval encloses grass, with a simple covered timber stand on the long straight. Real 04, 07–08 and 12–14, games 03 and 04. |
| Town and valley rim | Painted fascias sit under corrugated shop roofs beside a matatu and a moving boda-boda. The road shoulder opens onto successive spurs of the Kerio Valley under equatorial cumulus. Real 06, 09–11 and 15, games 01, 03 and 05. |

As on Caribana, place individual moving figures near the rider and batch distant shapes. Keep the escarpment fixed in world space and the paint and gravel grain at physical scale. Release all course materials, textures and buffers with the scene. Capture six matching views with the same HUD state through the simulated bike. Measure actual submissions on the opening and in town with the procedure in the performance design.

The finished grade rises or falls one percentage point for each resistance level above or below the distance-weighted mean. Over all fourteen stages this gives 378 m of climbing. The compacted laterite, two tree cutouts and distant valley use original generated artwork. Trees and foliage remain in road sections; only the approach to the escarpment reveals the painted valley. The field, dirt oval, covered stand, market, matatu, maize plots, posts and wire are native geometry. Runner packs use bounded instanced joints, and the grazing heads and the boda-boda use the same ride clock. The scene releases each owned texture, instance buffer, geometry and material.

Use the [six Iten views and photo sources](../../../worlds/iten/scenery/README.md) to place the pond, training pack, farm edge, old Kamariny stand, market and Kerio overlook beside the existing ride. Show the historic covered stand on the far straight. Keep the road outside the track. Carry the same rider height across the twin dirt ruts and the town frontage.

Tie the bird’s feeding tilt, the bend of the maize leaves, the coach’s watch arm, the vendor’s reach and the canopy bank to ride time. The clock also controls the runner pack, grazing cattle and boda-boda. Keep the pilot under the wing and the crake’s feet on the shore throughout their motion. Follow the bend in the road as the camera looks across the stadium or rim. Keep a steady chase when the rider prefers reduced motion.

## Holi in Jaipur (#2143)

The legacy race follows the sprint class through the shared road renderer. Preserve its workout and progression while giving the gates, festival and palace a position along the course. Map Select supplies the original GCN plan to Race Setup. The lazy authored-course renderer loads the same-origin Jaipur GLB and its arc-length profile. Race time owns the dancers, throws and traffic on both rendering backends.

| Rider position | Real and game references | What reads at riding speed |
| --- | --- | --- |
| Sanganeri Gate, 0.08 km | Real 01, 05, 11 and game 01 | Recess the arched opening and keep daylight visible through it. Place the first pavement stains and low shop roofs ahead. |
| Johari Bazaar, 1.36 km | Real 03, 10, 12–14 and game 05 | A repeating pink arcade follows the bend. Broken white linework, fabric awnings and goods distinguish shops while their undersides stay in shadow. |
| Hawa Mahal, 2.92 km | Real 06, 12–13 and game 04 | Five narrowing tiers of projecting windows read across the street. Deeper oriels and domes break the silhouette above the roofline. |
| Festival crowd, 4.58 km | Real 02, 04, 07–09, 15 and games 02–03 | Stagger the dancers’ throws. Follow the raised hand above the head through release and back to chest height. Overlapping translucent powder grows above the throw, drifts and clears, leaving the centre line visible. |
| Market traffic, 6.21 km | Real 03, 07, 10, 14 and game 01 | An auto-rickshaw has a small front wheel, open sides and canopy. Keep moving traffic, parked scooters and resting cattle at distinct depths. |
| Chandpole, 8.12 km | Real 01, 05, 11–13 and games 04–05 | Chhatris stand clear of the shop parapets. Behind the second city gate the fort follows a fixed ridge in the spring haze. |

Reserve the middle of the street for the rider. Model the auto on the left with a single front wheel leading two rear wheels. It travels in the same direction as the bike. Leave the shopping aisle behind the piers in shade, with the shopfronts recessed below the jharokhas. Widen the gate openings past the road edges. A pair of domed pavilions stands above the painted flower panels at Sanganeri. Two levels of arches rise over Chandpole. Compare the silhouette and the clear lane at each approach with the [rider view study](../../../worlds/jaipur/SOURCES.md#rider-view-study).

Batch the arcades and road wear by distance and bake shadow into recesses. Use shared actor geometry, a bounded pool of powder puffs and a single race clock. Release the pool, its materials and any generated textures on exit. Match Caribana’s fixed skyline and animate only where the rider can see the result. Compare six HUD-visible views at matched distances. Measure submitted frames, p95, worst interval, peak calls and advancing distance on the opening and the busiest market stretch after nine seconds of warm-up.

## Trinidad J’Ouvert (#2145)

Keep the existing J’Ouvert soundtrack, Frederick Street identity and GCN sprint plan. Map Select supplies the class to Race Setup. The lazy course renderer loads the same-origin GLB and stage-based road profile, and the existing race engine owns resistance, cadence, pause and progression. No additional rider feedback appeared in the issue-title search.

| Rider position | References | How the feature reads on Low |
| --- | --- | --- |
| Frederick Street, 0.08 km | Real 01, 07, 11 and 15, Frederick Street photographs, games 02 and 03 | Lit openings alternate with shutters behind iron galleries. A fabric valance lifts beneath the balcony opposite a mirrored storefront. The hills stay visible above the street. |
| Blue devils, 1.43 km | Real 02 and 06, Trinidad traditional mas photographs, games 01 and 05 | A blue figure leans into the crowd and swings a loose chain below curved horns. A nearby musician beats a tin drum. Bright pigment rises above the dancers while the centre stays clear. |
| Soca truck, 2.68 km | Real 04–06, Trinidad sound truck views, games 02 and 05 | Tyres turn beneath a pale cab and an open stage. Twin speaker cones sit behind protective grilles and a diagonal truss carries pools of coloured light. |
| Pan side, 3.67 km | Real 03 and 08, local pan yard photographs and instrument diagrams, games 03 and 04 | Under a fringed canopy, musicians in matching shirts play shallow silver pans on a wheeled rack. Rubber-tipped sticks rebound from separate notes above the deeper skirts. |
| Red House, 4.82 km | Real 09–12 and 14, Parliament photographs and Woodford Square study, games 03 and 04 | A red flag with a white-edged black diagonal flies above the square. Light picks out the Red House arches and pediments below a high cupola across the railings. |
| Dawn, 5.93 km | Real 01, 07, 09–11 and 13–15, skyline and cathedral photographs, games 01 and 03 | Birds cross a pale band of dawn above the promenade. Tall palms and spreading almond branches frame a rose window between two light bell towers. |

Use the local Port of Spain photos for buildings and geography. Real 04–06 depict celebrations in Aruba and Jamaica and inform only crowd density, light and paint. Real 03 informs band spacing; the Trinidad pans in real 08 supply the instrument details. Caribana’s speaker silhouettes, bounded crowd batches and fixed skyline provide comparisons for the original models. Keep the truck, dancers, pan players and powder on race time. Reuse the world music player and its volume control. Release shared geometry, textures and materials on exit. Record six matched rider views and report actual submissions, p95, worst interval, draw calls and advancing distance for both tablet runs.

Frederick Street and the mas band

Break the long shopfront into bays of different heights. The first gallery projects beyond an arcade of slim posts and pierced ironwork. Catch stripes of light on the neighbouring glass and leave the ridge visible between the two sides. A striped shade attached along its top edge lifts at the hem with the breeze.

Let the blue figure crouch and swing the chain from a moving wrist. Follow the tin player’s right stick to the upper face of the drum. Keep sharper, brighter pigment close to the source of each throw and let the softer edges drift. Give each adult a distinct face, costume and stance. Avoid copying individual performers. Reserve the centre for the rider, including on the sprint into the truck section.

The sound truck and the pan side

Give the truck distinct cab, chassis and trailer sections. Keep a clear gap between the dancers and the axle ends. Drive the tyre rotation from the same travel as the cab. Show the rings on the rear bass array, a braced stage rail and a band of light along the upper deck.

Set the lower-pitched instruments beside the short-skirt pans. The shallow instruments have a bright rim and a sunken face with individual note patches. Each player reaches for two different notes. The shorter stick strokes follow the head of the mallet and rebound above the note after the strike. Keep the players, pans and canopy on the same rolling frame.

The square and the morning skyline

Keep the view of Parliament open between the tree crowns. A dark iron fence stands in front of the light arches and the central roof steps back to a columned lantern. The red flag carries a diagonal from the upper hoist to the lower free corner, edged in white. Attach the short edge to the staff throughout its motion.

The final opening suggests a turn towards the eastern end of the promenade. Keep the paired clock and bell towers lighter than the lower stonework, with a circular window between them. Vary the height of the palm crowns and spread the lower almond branches into horizontal tiers. A small flock crosses the lighter sky with alternating flaps and glides. The six moving details use the course clock, with a fixed pose for reduced motion. The following camera eases back to the route after each landmark.

## Joshua Tree (#2144)

The legacy Park Boulevard ride uses a generic class world. Retain its 13-stage ramp session, cadence and target resistance. Map Select and Race Setup open the native course through the lazy race-world renderer, which reads the same-origin GLB and the stage-based centre line. No other Joshua Tree rider feedback appeared in the issue-title search.

| Position | References | Rider view on Low |
| --- | --- | --- |
| Park Boulevard, 0.08 km | Real 03–05, 07, 10–12 and games 02 and 05 | The yellow centre lines sweep between gravel banks. Short broken trunks and forks support uneven shaggy crowns. Sparse creosote and sage leave visible gaps between the trees. |
| Hidden Valley, 4.25 km | Real 02, 08, 13 and games 01 and 03 | Warm light picks out separate weathered blocks and cracks. A climber changes holds above a belayer, with parked cars at the turnout below. |
| Skull Rock, 9.78 km | Real 02, 06 and 13 and game 03 | Deep shadow inside two eye sockets and a nasal opening gives the weathered boulder its silhouette, with other jointed granite behind. |
| Jumbo Rocks, 12.37 km | Real 01, 08 and 13 and games 03–04 | Separate tent pitches, tables and pulled-in cars fill gaps among rounded boulders at the foot of the climbing wall. |
| Cholla Cactus Garden, 17.63 km | Real 09 and 15 and games 02 and 04 | Low branch clusters with pale tips catch the sun against a darker foothill. The gravel between the plants remains visible. |
| Mountain outlook, 22.31 km | Real 04, 05, 10, 14 and 15 and game 05 | The road crosses open scrub beneath a fixed Little San Bernardino skyline. Long warm shadows identify the direction of the low sun throughout the bend. |

Use Caribana’s fixed distant skyline and independently culled near detail. Bake rock seams and ground wear, batch roadside plants, and retain the limbs, spines and rock recesses at low detail. Animate climbers from the ride clock with shared geometry. Stop updating distant actors and release buffers and textures when leaving the race. Compare six matched rider-height views with the HUD visible. Measure actual submissions, p95, longest frame time, draw calls and advancing distance through both moving samples.

### The road from the west entrance to Pinto Basin

Use the [field references](../../../worlds/joshuatree/README.md#park-boulevard-at-sunset) for light, scale and silhouettes. The six views above belong to a compressed training route. Keep its order, including Skull Rock before the Jumbo Rocks turn. Put a low sign on a masonry base by the first stand of Joshua trees and repeat brown trail signs only at entrances. Separate dark sandstone-coloured joints, pale sunward granite and lavender shadow. Cast the long plant shadows towards the same side of the road as the bike shadow.

Shape each climbing face as a solid outcrop with an inset crack and footholds. At 4,272 and 12,396 m the rope runs from the climber’s belt over the wall to the belayer. Alternate reaches with planted holds. Use local coordinates for the crack, the top of the rope and the stance so a gradient change cannot leave the belayer suspended. Use the same ride time for the banking raven and its wing beats. Stopping the clock freezes both, seeking back restores the same pose and leaving the site hides each actor. Reduced motion keeps the normal road camera and a fixed pose.

In the saddle view, separate the two sockets of Skull Rock from the nose with a sunlit bridge and let the nearer cheek overlap the base. Turn the camera towards each site on the approach, then ease out while the subject is still ahead. Keep the rear tyre above the route display. Group geometry by distance. Reserve the most detailed spines, torn leaf skirts, flowers, camping furniture and stone fractures for the near side of each scene. Leave the view across the wash open to several ridges at different distances.

## Junkanoo, Nassau (#2146)

Preserve the 22-stage GCN class and the existing world soundtrack. Give the race a physical Bay Street course with original Nassau landmarks. Map Select and Race Setup pass the rider into the lazy course renderer, which loads the same-origin GLB and its arc-length profile. No other Junkanoo issue appeared in the rider-feedback title search.

| Rider view | Real and game references | What remains legible on Low |
| --- | --- | --- |
| Bay Street, 0.08 km | Real 07, 11, 13–14 and games 01 and 04 | A narrow floodlit lane between colonial shop galleries, Bahamian shutters and freestanding barriers, with raised grandstands behind the spectators. |
| Valley Boys, 2.31 km | Real 01–06 and games 02–03 | A giant original crepe-paper lead piece, its cut fringe and high headpiece reflecting the floodlights. The group name is readable over the crowd. |
| Saxons, 4.76 km | Real 03–04, 09–10 and 12 and games 01 and 03 | Shoulder straps hold the goatskin drums. Hands swing cowbells, horn bells point above the players and the Saxons banner identifies the troupe. |
| Rawson and Parliament squares, 7.24 km | Real 07, 13–14 and games 01 and 05 | Leave a sightline past palms to the seated Queen Victoria on her plinth, the pink government buildings, white verandahs and louvred shutters. |
| Roots, 9.48 km | Real 02, 05–06 and 08–09 and games 03 and 05 | A distinct lead silhouette, group banner, fringe, spectators on tiers behind their barriers and black, aquamarine and yellow flags. |
| Prince George Wharf, 12.12 km | Real 01, 13 and 15 and games 02 and 04 | Bands leave paper on the tarmac. A break in the shopfronts reveals water, the cruise-ship decks and a pink sky behind the wharf. |

Real 10 depicts the Harbour Island band and informs drum scale and carriage. Use the Nassau street photographs for local buildings. Compare the distant harbour and moving parade foreground with Caribana’s skyline and bands. Batch the paper, barriers and musicians, animate from race time and release geometry, materials and textures when the rider exits. Match six HUD-visible viewpoints and record submitted FPS, p95, longest interval, peak calls and distance through the two one-minute tablet rides.

Use [the Nassau photographs and six rider views](../../../worlds/junkanoo/scenery/README.md) for the bleacher height, balcony openings, costume silhouettes and street light. Check that faces sit above the rails, shop names read left to right and upstairs shutters sit above the ground floor. Keep the shop and stand images upright when importing the Blender meshes.

Build original folded and fringed panels around each performer. Let gaps in the fans show the lit crowd behind. Place the musicians beside the riding line. Carry the paving across Rawson Square. Separate the central clock and portico from the outer government buildings. Leave the approach to the harbour open enough to see through the amphitheatre ribs to the ship.

Animate the hand fan from the wrist, the costume petals from their roots and the slide along the trombone’s tubes. Keep the flag attached to the pole, the dancer’s planted foot on the road and the launch at water level. Use ride time for the moving groups and hold every pose and the rear chase in reduced motion.

## Kīlauea Lava Road (#2147)

The route compresses Crater Rim Drive, the vent fields and Nāhuku into the original class distance. Preserve the six GCN stages and existing soundtrack. A same-origin GLB and arc-length course load through the normal Map Select and Race Setup flow. Keep the existing violet sky, cool moonlight, volcanic haze and sun below the horizon as requested in rider feedback #936. Recoveries can descend while efforts climb. The map preview samples the same physical grade as the race.

| Rider view | Local and game references | What the rider sees on Low |
| --- | --- | --- |
| Lava fields, 0.08 km | Real 01, 05, 07, 11 and 13 and games 01 and 04 | Double yellow markings break where a black flow has cut the old surface. Rounded ropes and crumpled skin contrast with angular clinker. Mauna Loa forms a fixed, gently rising shield behind the flows. |
| Wahinekapu, 1.54 km | Real 06, 08–09 and 14 and games 01 and 04 | Low rails border scrub and open vents. Unequal columns form at the cracks, expand, drift and fade with the race clock. |
| Sulphur Banks, 2.62 km | Real 06, 08–09 and 14 and game 04 | Mineral aprons put pale yellow and ochre edge deposits around the steaming openings. |
| Nāhuku, 3.94 km | Real 02, 12 and 14 and game 05 | Tree fern fronds and red lehua flowers gather above a dark tube mouth recessed into the bank beside the road. |
| Halemaʻumaʻu, 5.68 km | Real 03–04, 10 and 15 and games 01–03 | A near rim drops through broken benches around a broad recessed basin. A glowing, crusted lake sits on the floor and a drifting plume catches light beneath. |
| Dusk, 7.24 km | Real 03–05, 11 and 15 and games 01–03 | The low orange reflection concentrates under the crater cloud. The shield and violet dusk remain visible around it. |

At the vents and Nāhuku let the camera turn a little toward the right while moving its target with the bike. Open up a wider, higher view toward the left at both overlooks. Ease the camera into and out of each turn. Avoid locking on a point as it passes behind the rider. Check the submitted shoulder span against the approach, including just past the landmarks where a fixed target can pull the view backwards. Reduced motion keeps the ordinary chase camera.

At Halemaʻumaʻu keep the dark lake plates visible between narrow incandescent seams. Give a few seams a rising lip of fresh lava and a wider, wind-blown plume at the source. Use the submitted height of the moving edge and displacement of the plume to check motion, pause and reduced motion on the ride clock. Preserve a dim band of violet sky above the shield.

Use the [rider view study](../../../worlds/kilauea/SOURCES.md#rider-view-study) to distinguish each approach. Light the edges of the folded flows and the cut faces of clinker. Keep small ʻōhiʻa on the open flow and tall tree ferns in the forest. Clear the dry trail, cedar walk and lit entrance of scattered landscape props. Build the caldera walls as successive steps down to one level lake with dark outcrops. Tint the inward faces with reflected light and fade the distant shield into the existing sky.

Keep near rock, ferns and fissures anchored to the grade; draw the distant shield once. Adapt Caribana’s bounded foreground batches to steam, tree ferns and clinker. Across the street references, Real 01, 02, 07 and 11 show neighbouring Chain of Craters Road and inform surface and vegetation. Real 12 supplies Crater Rim Drive itself. Use the game images for light contrast and approaching silhouettes. Keep the source photographs in their credited reference directory. Release all textures and instance buffers on exit.

## Knicks Championship Parade (#2148)

Keep the existing championship parade, New York morning light, street banners, moving floats and original soundtrack. The native course anchors the class grade and public landmarks to the race distance. Load Broadway’s existing street model and crowd only when entering this course. The rider advances through the map via Map Select and Race Setup. Sprintavals keeps its eighteen original stages, cadence, resistance and video timing.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Bowling Green, 0.08 km | Real 07–08, 10, 13–14, the plaza and Cunard photographs, games 01 and 05 | A bronze bull lowers its head on the cobblestone apron. A city flag ripples by the park fence. Rows of arched windows face the curved corner across Broadway. |
| Float, 1.42 km | Real 01–04, the parade photographs and games 02 and 03 | A white-cab truck tows a skirted flatbed. A basketball rises above its railings. The wheels turn beneath a deck of celebrating passengers while paper falls from office windows. |
| Trinity at Wall Street, 2.65 km | Real 09, the Trinity Church entrance and clock photographs and game 04 | A dark and gold clock moves above the bronze doors. Stone buttresses flank the lancet windows. The iron railing and raised churchyard continue behind the Wall Street sign. |
| Open decks, 3.88 km | Real 06, the bus deck photographs and vehicle diagram, games 02 and 03 | A line of open-top buses rolls with the floats. Passengers wave from rows of seats above a long band of reflective glazing. The rear wheels turn in pairs under orange and blue panels. |
| St. Paul’s Chapel, 5.27 km | Real 05 and 11–12, the restoration photographs and games 04 and 05 | A pale clock tower rises behind the columned portico. A striped pennant lifts above the Fulton Street corner. Bronze-toned route markers interrupt the grey sidewalk. |
| City Hall, 6.69 km | Real 05, 11–12 and 15, the skyline and park photographs and games 01 and 05 | A stepped terra-cotta tower and patinated roof rise beyond the park. Water arcs from the fountain between lamp standards and orange and blue celebration banners. |

Real 01–04 show the US women’s national soccer team parade and supply proportions of floats, fan barriers and viewing distance. Real 06 shows a transit bus and supplies vehicle scale. All Knicks colours and designs come from original game assets. Feedback #900 requires continuous float, crowd and ticker motion. Keep wrapped objects outside the visible interval, fade a paper fragment at each end and use the ride clock for pause and reduced motion. Use bounded buffers and release all native course textures and batches.

Bowling Green and the floats

A lowered bronze head, broad shoulders and outward-curving horns distinguish the bull. Show the hoof shadows against the lighter courses of stone. Curve the limestone frontage opposite the arched arcade and keep the opening clear of the repeated canyon blocks. Keep the striped flag attached at its hoist as each section bends in the wind.

On the floats, the axle positions follow the cab and trailer. Integrate wheel angle from the same 2.2 m/s travel as the vehicle positions. The passengers and livery are original designs. Tie the balloons to the deck and use the road slope under both axles. Keep confetti close to the older windows and scatter settled paper near each kerb.

Trinity and the open decks

Show the church from the Broadway entrance with Wall Street opposite, buttresses to either side of the central tower, dark iron railings and the clock below an octagonal spire. Thin gold hands follow the ride clock. Show the sign as a black blade with white lettering.

Keep the buses in the gaps between the rolling flatbeds on the same side of the street. Derive their distance from the shared parade speed so they never reverse or pass through one another. Bind the motion of the upper-deck fans and the wheels to the same clock. Grade the body between the front and rear axles. The bus must stay in its own lane throughout the ride.

St. Paul’s and City Hall Park

Distinguish the chapel from Trinity by the pale clock tower behind its recessed four-column portico and pediment. The corner marks Fulton Street. The honorary street blade and a small striped fan pennant pick up the orange and blue of the passing parade. Preserve the bronze pavement bands and separate the street furniture from the cycling lane.

The park opens a longer sightline to the Woolworth Building. Draw the shaft as grouped bays with glazed openings and narrow light piers. Change the number of bays as the mast rises, then step back to the green roof with dormers and corner turrets. Place the fountain to one side and step the water outwards in parabolas over the basin, cycling the droplets on the ride clock.

## Kona Ironman (#2149)

Use the course renderer from normal Map Select and Race Setup. The distance-weighted resistance sets each stage’s physical grade; the map panel reads the same sampled elevation. GCN’s High Intensity Race Day Effort has seven stages lasting 25:05, with a three-second offset. Keep the existing world soundtrack. No other Kona issue appeared in the rider-feedback title search.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Queen K, 0.08 km | Real 01–02, 05–08, 11 and 13–14; games 01 and 05 | Double yellow and white markings follow straight, rolling tarmac with a wide paved shoulder. Angular ʻaʻā and smooth pāhoehoe flank the road. Hualālai and the higher Mauna Kea silhouette stay fixed inland. |
| Coral, 1.53 km | Real 02, 05–08 and 13 for the dark verges; games 01 and 03 | Names on the verge are made from separate irregular pale stones. Dry fountain grass bends in the same crosswind across adjacent patches. |
| Aero riders, 3.24 km | Real 03, 04 and 10; games 02 and 05 | Triathletes ride apart on the shoulder, with forearms on the extensions, aero helmets, numbers and dark disc wheels. |
| Aid station, 4.92 km | Real 03–06 and 09–10; games 02 and 04 | Volunteers reach from behind cones and fold-out tables stacked with bottles. Tents and race bunting are visible before the rider reaches the station. Real 09 supplies crowd and banner scale at a Kona event. |
| Coast, 7.30 km | Real 07, 08, 12, 13 and 15; games 03–05 | Pacific blue and wind-driven surf meet black shore shelves. The near road remains sharp and the low heat shimmer stays in the distance. |
| Aliʻi Drive, 9.51 km | Real 09, 12 and 15; games 02–04 | The shoulder becomes a palm-lined seafront street with spectators, race banners and the finish arch. |

Adapt Caribana’s three depths to the foreground cyclists, the mid-distance station or finish and the fixed inland shields and ocean. Batch bike frames, wheel rims, bottles and grass. Wind, distant optical shimmer and the pedalling motion use the race clock. The course owns and releases its instance buffers, original textures and materials. Preserve the full sourced reference folder.

### Keāhole, Hāwī and the return to the pier

The [visual study](../../../worlds/kona/README.md#from-keāhole-to-the-pier) follows the six mock views. Keep the seven-stage centreline, grades, music and UI. Model the following in metres relative to the road tangent.

- Set the top-heavy airport cab on a cream shaft behind hangars. Shape the reddish ʻaʻā as broken plates with deep crevices. Raise the coral on a sloped face with the text running in road order. Keep rocks and grass outside the paved edge. Ground shoreline and road furniture using the same height function as the exported land.
- Give the three moving cyclists deep front rims, a rear bottle and paired extensions. Keep the solid rear discs in the game brief. The town needs a row of shallow arcades with projecting cornices, striped cones against the lighter pavement, coolers and clustered bottle tops. Place the moving hands outside the shoulder lane.
- Cut inlets into the lava. Group shallow water, broken foam and bare ledges together. Taper the concrete light to a platform with open rail and lantern. Drive its soft pulse, each volunteer’s reach and a staggered wave in the finish flags from absolute ride seconds. Bound the number of repeated parts and reuse buffers. Dispose with the course.
- Set a white louvred belfry above dark stone, an open gallery and a busy stretch of shade. Lead the rider onto a dark carpet with red side panels, a framed clock and a spray of flowers. Bake rigid details into the course mesh.
- Blend the sightline toward a point that travels ahead of the rider. Check the whole course including the last few metres with both camera modes. Compare the exports at 80, 1,530, 3,240, 4,920, 7,300 and 9,510 metres and check the final arch beyond the last mock.

## Koppenberg Cobbles (#2150)

Load the native course from Map Select and Race Setup. Preserve the ten original stages of GCN Training’s Low Cadence Strength Builder and its three-second video offset. Base the long climbs on the hard stages, concentrating their ascent in short, signposted ramps where the terrain reaches 22%. Ease the settling grade between ramps. Sample that same line for the race profile and riders, spectators and cobbles.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Melden farm lanes, 0.08 km | Real 05, 07, 11, 13–14 and game 05 | Brick farmhouses and pollarded poplars flank a patched approach through ploughed fields. |
| Foot of the Koppenberg, 1.06 km | Real 01, 04, 06, 08 and games 01–02 | Concrete gives way to wet, domed setts. Moss collects at the verges and polished crowns pick out the riding line. |
| Steep chute, 2.39 km | Real 01–04, 08, 15 and games 01–03 | A short 22% pitch narrows between undercut grass banks. Only two riders fit abreast. |
| Race crowds, 3.74 km | Real 01–03, 06, 09–10 and games 02–04 | Fans lean over the metal barriers and wave yellow Flemish lion flags. Race signs and a canvas beer tent break up the banks. |
| Wooded crest, 4.90 km | Real 02–03, 08, 11, 14–15 and games 02 and 05 | Bare branches and early leaf buds close above the last wet stones. Spring mist softens the trees across the next field. |
| Melden overlook, 5.32 km | Real 05, 07, 11–14 and games 04–05 | Beyond a row of poplars, Sint-Martinus has a dark rectangular tower, pointed spire and pitched nave above the Scheldt fields. |

Real 01–03 are Koppenberg race views. Real 04–10 show the neighbouring Paterberg and inform barrier scale, cobble patterns and temporary race infrastructure. Real 12–13 establish Melden’s church and the surrounding sightline. Adapt Caribana’s fixed landmark and depth layers to the church, trees and foreground banks. Keep flag deformation, spectator gestures and drifting mist on race time. Batch the crowd and flags, bake stone wear and release all course resources on exit.

Use the [Steengat photographs and rider views](../../../worlds/koppenberg/scenery/README.md) to distinguish the gutters, steep banks and woodland from the concrete approaches. Keep the crown under the tyres through the 22% ramp. Put the plaque flush with the setts at the approach and leave the riding line free of angled barrier feet. Spread the crowd vertically as the cut deepens. Place bluebells in the patches of light behind the first trees.

Turn the cow’s neck toward the grass, the marshal’s arm toward the road and the photographer’s camera toward the rider. Keep both clapping hands in front of the railing and the woodpecker above the road. Spin one of the café’s display wheels above the terrace. Use elapsed ride time for these movements and steady poses in reduced motion. Follow the changing grade through the crest and aim along the lane as the church emerges from the mist.

## Oude Kwaremont (#2151)

Map Select opens the class-backed solo race. GCN Training’s Cobbled Mayhem has eleven stages over 40:00 with a three-second video offset. The final series of hard intervals carries the 2.2 km cobbled drag from 12.80 to 15.00 km. The village is the steepest part. Use the same physical centre line for the race, camera, gutter stones, crowd rails and elevation profile.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Kluisbergen approach, 0.08 km | Real 09, 14–15 and games 03–05 | A tractor sits outside a low brick farm gateway. Pollarded willows, furrows and clipped hedges divide the pastures. |
| Foot of the Kwaremont, 12.84 km | Real 03–05, 11–12, 15 and games 01 and 05 | Damp, crowned setts climb past a cut bank. Smooth gutters, puddles and muddy verges follow the bend. |
| Village square, 13.56 km | Real 01–02, 10, 14 and games 01 and 03 | Painted rider names lead between cafés to the white church, stone tower and pollarded lindens of Kwaremontplein. |
| Beer tents, 14.12 km | Real 06–08, 13 and games 01–02 | White and glazed marquees step up the slope. Fans watch from decks above the bars and speaker stacks beside a course screen. |
| Upper drag, 14.65 km | Real 03–06, 11–13 and games 02, 04–05 | Fans lift handmade signs and wave yellow lion flags behind the rails. Club colours hang above the damp stones. |
| Melden and Kluisbergen fields, 15.28 km | Real 07–09, 14–15 and games 03–05 | Past the barriers, a roadside café and the cycling panels frame a view over spring fields, farm roofs and muddy hedges. |

The reference photographs distinguish the deep temporary VIP structures in real 07–08 from the permanent village façades in real 02 and 10. The gate in real 14 belongs to a Kluisbergen farm. Use original lettering and race banners. Adapt Caribana’s close animated participants, middle-distance structures and stable far skyline to the fans, village and fields. Instance animated figures and flags, batch buildings and barriers, and release course-owned textures and geometry at race exit. Rider feedback search found only #2151.

Follow the bend by aiming down the road from the moving rider. A fixed target can pull the camera across the rail once the rider passes it. Ease the sideways look in and out and account for the steep pitch around the square. Leave the chase view straight in reduced motion.

Shape the gutters and damp verges along the existing centre line. Group farm wings around a gateway. Open a gap in the village to show the bell tower and lindens. Step the hospitality decks up the climb and keep the profile display clear of the road. Use the [rider view study](../../../worlds/kwaremont/SOURCES.md#rider-view-study) to distinguish the village from the temporary structures and from the roadside panels beyond the crest.

Keep signs above the front row at the square, the marquees and the last rails. Move each supporter’s hands with the board, bend the elbows and vary the lift along the road. Draw only the nearby groups. Use the same race clock as the flags, including its held pose during pause and reduced motion.

## Kyoto Hanami (#2152)

Use the normal catalogue and solo race entry. The eleven original stages of GCN Training’s Cadence Training to Improve Pedalling run for 25:00 from the beginning of the video. Extend the distinct sections of the Philosopher’s Path to the class-derived 10.400 km course. Keep the canal alongside the path, place bridge abutments on opposite walls and sample the physical grade for the map and HUD.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Nanzen-ji, 0.08 km | Real 13–15, the Sanmon photographs and games 03–04 | A visitor turns a red paper parasol beside a single tall stone lantern. Broad steps rise to the open middle bays of a two-tier timber gate under flared tile roofs. |
| Lake Biwa canal, 1.54 km | Real 01–04 and 10–11, the petal and duck photographs and games 01 and 03 | Two spot-billed ducks part the floating blossoms. Low cherry boughs lean over the sloping stone banks. Long granite slabs run through the gravel path. |
| Stone bridge, 3.28 km | Real 02–03, 05, 08–11, bridge photographs from both banks and game 05 | A calico cat turns on the near cap of a granite bridge. A short deck, incised nameplate and low, open rails cross the water above a raft of petals. |
| Hanami, 5.42 km | Real 01–03 and 06–09, travel photographs and games 01–03 | A visitor raises a camera beneath the cherry branches. Pairs of strollers, bright coats and backpacks line both banks, leaving room for the rider between the paving strips. |
| Tea houses, 7.46 km | Real 06–08, 10 and 11, shopfront and tea photographs, games 02–04 | A split indigo curtain stirs under lanterns at an open timber shop. Bowls and triangular sweets sit on trays beyond the carved path marker. |
| Ginkaku-ji garden, 10.04 km | Silver Pavilion photographs, elevation, garden plan, real 13–15 and games 03–04 | A grey heron looks over the pond beneath the Silver Pavilion. Dark eaves, bell-shaped windows and a bronze phoenix rise beyond clipped pines and raked sand. |

Real 12 is the Philosopher’s Walk at Tatsuno in Hyōgo and supplies the stone-marker convention only. Real 13–15 establish Nanzen-ji’s gates. The northern gate is an original interpretation of the Ginkaku-ji approach. Use the daytime photographs for spring light and game 02 for contrast between petals and the riding line. Adapt Caribana’s physical separation of near participants and far skyline to visitors, bridges and green mountain ridges. Batch walkers and small drifting petals, keep the visible canal section bounded, and dispose the course-owned textures, batches and materials on exit. The issue title search found only #2152.

At the south end, frame five bays between long tiled walls. The two outer bays lead to stairs. Leave three central openings and place one large stone lantern near the foot of the approach. A visitor holds a paper parasol by its handle, turning its ribs with the ride clock. Keep the steps to the side of the riding line.

Use two bands of granite set in pale gravel to pick up the pattern of the old tram slabs. Visible forks and low blossom sprays lean over the canal. Leave room between the crowns for daylight. Set the ducks just above the water surface, a little way apart. Their dark bills end in yellow and their wakes widen behind them. Pause and reduced motion hold the poses. See [the Kyoto reference photographs](../../../../worlds/kyoto/SOURCES.md).

A low stone bridge reaches from one bank to the other. Give it four larger terminals and open rectangular gaps under the cap. Keep the piers on the banks so the scattered petals can pass under the centre of the bridge. Sit a calico cat on the nearest terminal and let its head turn on a pivot at the neck.

Bring visitors closer together at the hanami bend. A body, hat, bent arms, camera and lens should still read as one person when viewed from the side. Move both arms together at the shoulders with the camera cradled between the hands. Keep the photographer on the shoulder with the passers-by and a break in the branches overhead.

Read the engraved path marker before the shop. Leave space for the overhanging eaves, porch and dogleg of the sales counter. Light the pale timber with a row of lanterns, with the dark indigo curtain in front of the shop. Hang each panel by its upper edge so the hems can lift separately.

The garden is an imagined closing view beside the cycle path. Keep the two-storey Silver Pavilion low against the pines. Contrast gridded openings below with pale upper panels and bell-shaped openings above. The bronze phoenix rises over the roof. Ripples break up the reflection. Flat-topped sand, parallel raked strips, clipped shrubs and rocks lead the eye to a grey heron at the water’s edge. Its crown, eyes and bill turn together.

## Chicago Lakefront Trail (#2153)

Use the normal catalogue, race setup and native course renderer. GCN’s 25 Minute Sprint Intervals has sixteen original stages over 25:30 and a three-second video offset. Keep the grades small on the 10.525 km trail. The centre line, lane markings, beach edges, revetment and camera use the same physical coordinates.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Lincoln Park, 0.08 km | Real 01, 05–07 and games 01–02 | Mature park trees cast shade on a wide striped trail. Riders, runners and skaters approach between the inland lawn and the lake. |
| Harbour, 1.78 km | Real 03, 06–07, 10 and games 01 and 03 | Rows of masts and mooring fingers follow the harbour curve, with sailboats moving on the sheltered water. |
| North Avenue Beach, 3.54 km | Real 02, 11 and 13–15 and games 02–03 | The blue and white ship-shaped beach house rises beside umbrellas and a tall lifeguard chair, with lake and sand behind it. |
| Concrete revetment, 5.68 km | Real 02, 08–09, 12 and games 01 and 04 | Low waves break against staggered concrete steps. Lake fog stays low over the water while the paved line stays legible. |
| Oak Street Beach, 7.84 km | Real 02, 07–08 and 12–13 and games 03–05 | People sit on steps and gather around parasols. Blue Divvy bikes, runners and inline skaters pass in marked lanes. |
| Skyline overlook, 9.94 km | Real 01, 07–08, 10–11 and 15 and games 03 and 05 | The dark braced Hancock tower and bundled Willis Tower stand above the shoreline cluster across turquoise water. |

Real 04 depicts a trail at Geneva, New York and informs path scale only. Real 14 shows a smaller North Avenue beach building. Use the ship-shaped main beach house from the issue brief, with the shore and skyline proportions established by real 11 and 15. Caribana’s fixed skyline and detailed moving foreground translate to Chicago’s distinctive towers and the active path users. Batch the masts, beach furniture and wheeled traffic, keep secondary motion on race time and release each course-owned resource on exit. The world-specific feedback title search found only #2153.

Model the North Avenue Beach House with a streamlined blue-and-white hull, portholes and an open upper deck. Its current concrete structure was designed by Wheeler Kearns Architects and opened in 2000. [Chicago Park District, North Avenue Beach](https://www.chicagoparkdistrict.com/parks-facilities/north-avenue-beach)

Finish the six views from the saddle using the [additional photographs, plans and elevation drawings](../../../worlds/lakefront/README.md#south-along-lake-michigan).

- Lincoln Park has two-way cycle markings, a white ladder between paths, address bars and a lighter running surface. Globe lamps, stone benches, young trees and low willow branches break the shadow of the canopy. Equip the blue bikes with a curved down tube, mesh rack and rear wheel cover. Move the skaters’ weight over the loaded foot before pushing off.
- Belmont has three open rings with eight spokes each. Pack the finger piers with furled canvas, stays, fenders and shore power boxes. Leave a channel between them and the outer breakwater. Heel the sailing boats under a curved main and a smaller jib. Trail foam aft of the transom.
- Present the long north bow first. Use the white repaint with dark bands on the twin stair towers, blue rails and round lights. Open a passage through the centre and put diners under the awning. Arrange courts in rows, with a taped net between the teams. Pass, set and return the ball in arcs timed to the players’ hands.
- Shape the continuous four-tier shore in sections. Put people on the dry ledges with feet over the edge. Recess ladder rungs into the steel below pairs of hooked rails. Keep the low wet platform and sheet piling darker than the upper steps. Move the spray with each wave.
- Give Oak Street a lattice gazebo, turquoise umbrellas, low white chairs and a painted wall of original lake patterns. Keep a view across the sand to the Gold Coast.
- Use five full steel crosses and a short upper bay on the tapered Hancock tower. Stagger all nine shafts of Willis and separate the antenna pairs against the sky. Anchor the white wheel to Navy Pier with splayed legs. Turn the 21 spokes as a unit and counter-rotate 42 blue cabins. Keep each tower and the pier stationary as the path sweeps south.
- Use a short, smooth approach and return for each camera move. Keep the last look target ahead of the rider as it fades out. Reduced motion leaves the chase view in control. Drive the action from ride time and release the course resources on exit.

## Lake Louise (#2154)

The 8 km ride compresses the lakeshore and two nearby mountain roads into thirteen stages of GCN Training’s 20 Min Cardio Spin Bike Workout. Keep the lake at a single elevation. Place Victoria Glacier and the ridges in fixed positions so gaps in the trees reveal the same landmarks from different angles. Bake blue-green reflections beneath the cliffs and leave distant water clear enough to read the red canoe silhouettes.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Château forecourt, 0.08 km | Real 08, 13–14 and game 05 | Arcaded limestone walls and rows of windows rise from the terrace. Hikers cross between the lawn and the low stone parapet. |
| Canoe dock, 1.22 km | Real 04–05, 09–11 and game 03 | Red canoes leave a timber boathouse, their paddles dipping beside the dock against milky turquoise water. |
| Victoria Glacier, 2.68 km | Real 06–07 and games 01 and 04 | The hanging glacier sits in a notch between dark rock faces above its reflection, visible beyond the stone-lined gravel trail. |
| Bow Valley Parkway, 4.14 km | Real 02–03 and 12 and game 02 | Lodgepole pines and spruce close around a narrow asphalt bend. A park sign and timber bench mark a pullout. |
| Fairview shoreline, 5.86 km | Real 06, 10 and 15 and game 04 | The steep grey shoulder of Fairview drops into jade water. Hikers and road cyclists pass on the near side of the lake. |
| Moraine Lake road, 7.52 km | Real 01, 03, 14–15 and games 01 and 05 | The road turns past a signed viewpoint. Mount Temple rises beyond the lower tree-covered slopes. |

Use Caribana’s separate skyline and instanced foreground for the mountain profiles, groups of spruce, visitors and moving boats. The shoreline walls and benches follow the gravel path. Animate canoe paddles, hulls, hikers and cyclists on the race clock. Release the course-owned textures, instance buffers and materials on exit. The Lake Louise issue-title search returned #2154.

Use [six views from the shore and the road](../../../worlds/lakelouise/scenery/README.md) to frame the Château’s two wings, the floating dock, the shallow glacial flats, a forest creek crossing, a lookout and the high road. Keep the bicycle on the course beside the boardwalk and footbridge. Give the Bow Valley road two yellow lines and the Moraine Lake bend one. Change the shoulder from loose stone along the water to gravel and fireweed at the top.

Share the ride clock across the three existing movements and six new details. Pin the leading edge of the flag to the pole. Keep the dock attendant on the boards, the nutcracker high over the verge and the foam in the channel. Put the camera in the visitor’s hands and bend the flowers from their roots. Hold the last pose on pause and use steady poses and a rear chase in reduced motion.

## Alto de Letras (#2155)

Use the original twenty-seven stages of GCN Training’s Hank’s Hardest Training Session on a 22.150 km interpretation of Ruta 50. The lower bends cross coffee country before Fresno. Exposed ridges carry wax palms. Padua marks the transition to cloud forest and the final páramo. Model the distant switchbacks in the same elevation system as the rider and keep tall palms, town façades and rising traffic legible from a moving bike.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Coffee slopes, 0.08 km | Real 09–10 and games 01 and 04 | A picker reaches from a cherry-laden branch to a belt basket beside the terraced finca. Glossy coffee bushes alternate with broad plantain leaves and the drying beds catch warm light. |
| Fresno, 3.62 km | Real 06–08 and game 03 | A painted chiva climbs past timber balconies, a bakery and a stall selling fruit and arepas. Its roof luggage and bench seats stay visible under the red and white clock tower. |
| Wax palm ridge, 7.68 km | Real 01, 10–12 and games 01 and 05 | Pale ringed palm trunks rise into crowns of individual drooping fronds. The road folds back below the exposed green ridge as the local cyclists climb alongside. |
| Padua, 11.84 km | Real 04, 06–08 and games 02–03 | The blue church and the cable tower identify Padua. A loaded lorry climbs past painted shopfronts and an aguapanela stall as the first cloud crosses the road. |
| Cloud forest, 16.92 km | Real 01, 04–05 and 14–15 and games 02 and 04 | Fern crowns and steep rock cuts frame switchbacks that disappear into moving mist. Cloud settles in the valley beneath the asphalt. |
| Páramo de Letras, 21.49 km | Real 02–03, 05 and 13–14 and games 02 and 05 | A helmetcrest hovers near silver-leaved frailejones and ochre tussocks in the cool grey light. The shelter and wooden board mark the 3,679 m summit. |

Keep the town vehicles upright in the climbing lane. Follow the road tangent through the grade, turn the wheels with travel and keep local cyclists clear of the rider. Derive all movement from elapsed ride time, including the picker's reach, clouds and the hummingbird's wings. Pause freezes that clock. Fade each camera turn before reaching its target. Keep the camera over the road and within eight metres of the bike so that the rear tyre clears the tablet route panel. Reduced motion holds the scene at its initial pose and keeps the chase behind the bike.

Use the [rider view study](../../../worlds/letras/SOURCES.md#rider-view-study) for the town and mountain silhouettes. The Caldas chivas and Murillo façades in the credited photographs supply construction and paint references for the modelled towns. The Cocora photographs establish wax palm proportions. Use the game views for riding-scale framing and contrast in the fog. Adapt Caribana’s moving traffic and layered skyline to the valley switchbacks, use shared assets for plantings and release route-owned buffers on exit. The issue-title search returned #2155.

## Lisbon Tram Hills (#2156)

GCN Training’s 15 Minute Strength Workout supplies sixteen stages and a three-second video offset. The route compresses Alfama’s climb into 6,337.5 m. The rails, cobbles and wire share the centre-line geometry with the tram. Keep the restrained composition requested in rider feedback #931. Use simple planes of sun and shadow through the lanes, then give each terrace a clear view of the river and a distinct landmark.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Tram 28 lane, 0.08 km | Real 01–04, 06 and 12, games 03 and 05 and the Carris fleet drawings | The driver looks through the divided front windows of a yellow 28E. Steel wheels turn on paired rails beside the rider. The raised collector follows the wire. |
| Sé Cathedral, 1.04 km | Real 04, 07 and 10, games 01 and 04 and the cathedral survey | The tram lane opens into the cathedral forecourt. A bronze bell swings over the steps, opposite the clock. Twelve spokes surround the centre of the rose window above the recessed portal. |
| Alfama beco, 2.18 km | Real 05, 07–11 and games 03–05, plus the guitar survey | At a flight of narrow steps a seated player plucks a Lisbon guitar with a curled head. Iron balcony rails, painted tiles, potted plants and washing frame the alley. |
| Santa Luzia, 3.36 km | Real 03, 08, 11 and 13, games 01–02 and the municipal gallery | Bougainvillea stirs under dark rafters. A tiled seat lines the terrace, with red roofs, white chimneys and the Tagus beyond the columns. |
| Portas do Sol, 4.70 km | Real 05, 09 and 13–14 and games 02 and 04, plus the maritime museum | A painted varino with a cream mainsail and triangular staysail crosses the river. Above the roofs the white towers of São Vicente stand apart from the dome. |
| Castelo de São Jorge, 6.02 km | Real 13–15, games 01–02 and the castle wildlife collection | Below the square keep a dressed arch stands out against rough walls. A blue peacock lifts its crested head and fans its train by the steps. |

Use the real streets and municipal tram photographs for proportions and materials. The reference folder has no direct cathedral portrait. The Sé’s twin fortress towers and rose window and São Vicente’s paired white towers follow the issue brief. Keep these silhouettes fixed above the roofs as in Caribana’s skyline. Batch repeated balconies and roof tiles into the street sections, animate tram travel, laundry and pedestrians on race time, and release course-owned resources on exit.

Keep the cyclist between the tracks. Space the two rail pairs apart so the Remodelado leaves a clear lane on a bend. Keep the 90 cm gauge on each pair. Set wheel rotation from distance and wrap the trim around the front and rear lights. Hang the Sé bell from a yoke inside the left opening. Swing the clapper about a separate pivot. Use ride time for both. Ease the view along the bend and let the angle settle before the cyclist draws level with the façade. Keep the normal follow view for reduced motion.

Face the beco down the street so riders can see the steps between the clothes and flowerpots. Put the guitarist’s forearm pivot at the elbow and the fingertips over the soundboard. At Santa Luzia, give the first opening a low seat faced with patterned tiles. Let the rider see the skyline through the second opening. Sway the hanging flowers about the edge of the rafter. Leave the dark beams, posts and climbing stems fixed in place.

At Portas do Sol put the two church towers and the Pantheon on separate terraces. Leave a strip of water clear for the painted hull and sails. At the castle, frame the lower threshold with pale dressed stone. Set the peacock on a low ledge where it reads against the light wall, with a separate pivot for the head and a spread of eye spots across the raised train. Cull each actor outside its approach.

## Loire Châteaux (#2157)

Use the nineteen stages of GCN Training’s Sweet Spot Endurance Training on a 12.200 km circuit linking compressed interpretations of the Loire and its tributary the Cher. Build four different château silhouettes. Chenonceau’s gallery must cross actual water, leaving sky or the opposite bank visible through all five arches. Chambord has a central lantern and a dense roofline. Chaumont and Amboise occupy separate high terraces.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Loire à Vélo levee, 0.08 km | Real 01–04, 12–13 and games 01 and 03 | Green cycle signs mark the embankment above sandbars and willow islands. Passing touring cyclists and the narrow ground shadows of poplars give scale to the wide Loire. |
| Chambord gardens, 2.12 km | Real 04–05 and games 02 and 04 | Round corner towers and a crowded slate roofline of chimneys, lanterns and turrets rise beyond symmetrical hedges and a still moat. |
| Vouvray vineyards, 4.32 km | Real 03–04, 11–12 and games 01 and 05 | Vine rows converge up the slope. Chalk cave doors punctuate a tuffeau ledge above the lane. |
| Chenonceau on the Cher, 6.58 km | Real 06, 13 and 15 and games 02 and 04 | The château’s long pale gallery lies across five open arches, with a separate tower at the bank. Moving water breaks the reflected arch rhythm. |
| Amboise river town, 8.92 km | Real 02, 08–10 and 14 and games 03–05 | The high terrace and round riding tower overlook a town of slate-roofed limestone houses. A flat-bottomed riverboat passes the quay. |
| Chaumont overlook, 11.60 km | Real 07, 08, 10 and 13–14 and games 02 and 05 | Pointed grey roofs crown the round towers of Chaumont above the slope. The final levee passes willows and low sandbanks in hazy summer light. |

The Saumur photographs (08–10) guide the relationship between cliff, town and river. For Amboise, use the royal château’s documented riding towers and terraced promontory. [Château royal d’Amboise, Les tours cavalières](https://www.chateau-amboise.com/les-tours-cavalieres-du-chateau-royal-damboise/).

Use Caribana’s fixed skyline and bounded moving foreground for the towers, the cyclists and the riverboat. Draw the repeating vine rows and avenues in sections along the lane, with softer detail at the opposite bank. Release course-owned materials, textures and buffers on exit. The Loire issue-title search returned #2157.

The route borrows its order from the workout. Use the [additional field photographs and plans](../../../worlds/loire/README.md#the-river-and-the-cher) to place the following details.

- Frame the levee with cool shade on the near bank. Keep its fine aggregate and warm gravel shoulders distinct. Use white direction blades in green frames with a bicycle and a small blue route tile. Separate poplar columns, broad plane crowns and low willow branches. Give the touring bikes loaded racks, keep them to one side and turn their cranks and wheels with distance.
- At Chambord keep the lantern above a compact square keep. Separate the outer pavilions with long low wings. Set relief on the cornices, contrast dark inlay with pale dormers and reflect the towers in the moat behind a gravel axis and curved beds.
- Place a single small brick-trimmed shelter among the Vouvray vines. Stagger the stakes along the rise. Split the tuffeau escarpment into ledges with ivy, arched recesses, dark cellar gates and houses with pale stone surrounds.
- Show the unbroken line of the roof over the five openings at Chenonceau. Vary the rhythm with nine roof lights, four projecting bays, a steep-roofed house, chapel and detached Marques tower. Continue the piers into moving reflections. Keep the canoe in clear water on the near side.
- In Amboise separate the great round ramp tower and the chapel spire against the sky. Stairs descend from the slate-roofed town to the quay. At Chaumont look into the open side of the court, between mismatched wings. Anchor the terraced village with trees and a stone embankment.
- Batch the toue’s dark hull, cabin, crew, rig and canvas. Break its reflection with a widening wake. A paddler reaches, pulls and recovers on the Cher. Common terns alternate wingbeats and glides above open water. Derive the movements from the ride clock, including after a seek. The chase camera follows the grade through the approach, turn and exit. Reduced motion skips the turn.

## Machu Picchu Road (#2158)

Keep the World Ride bend profile of 60 degrees and 48 m and the existing heading function. Rider feedback #939 explicitly calls out these turns. Transfer the alignment to the native race centreline, sampling heading through each bend. Use the original Step It Up workout clock and distance integration. Compress the real sequence from town to citadel into the ride.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Aguas Calientes bridge, 0.08 km | Real 03, 10 and 12. Games 01 and 02. | The bridge’s cross-bracing frames the town, the railway embankment and the first glimpse of brown water. |
| Urubamba gorge, 1.74 km | Real 03, 10 and 11. Games 01 and 05. | Fast brown water breaks against granite boulders below the outside verge. Overlapping green ridges enclose the gorge. |
| Hiram Bingham switchbacks, 3.88 km | Real 01–05. Games 03–05. | A two-tone shuttle rounds a bend above the exposed retaining wall. The narrow outer verge reveals the next cut in the forest. |
| Cloud forest, 6.22 km | Real 04, 06 and 09. Games 03 and 04. | Ferns and climbing bromeliads frame the patched road as cloud crosses the distant rock faces. |
| Inca agricultural terraces, 8.40 km | Real 07–09 and 13–15. Games 03 and 05. | Grassed terrace tops step down between dry granite retaining walls. Stone stairs cut diagonally across the rider’s view. |
| Citadel saddle, 10.37 km | Real 07–09 and 13–15. Games 02 and 05. | Roofless gabled walls and temple courts sit on the saddle in front of the steep asymmetric peak of Huayna Picchu. |

Use Caribana’s fixed skyline for Huayna Picchu and the outer mountains, with separate nearer rock faces and sectioned terraces. Bake shade beneath granite blocks and across the forest floor. Keep original shuttle art separate from shared bus geometry. Move the buses, broken water and drifting cloud on race time. Dispose of course-owned textures, materials and buffers on exit. The photo and game credits are in docs/worlds/machupicchu/SOURCES.md.

Follow the [six road views](../../../worlds/machupicchu/scenery/README.md) from the river to the citadel. Give the road bridge closely spaced silver crosses and the rail bridge open triangles. Place the hiking steps, guide and route board at the inside of the bend, with room for the bus to turn. Leave gaps between the main tree forks for epiphytes and show the hummingbird beside the hanging flowers. Distinguish the guardhouse from the roofless stone gables by its high ridge and deep thatch. Frame the last terrace against Huayna Picchu without routing the rider through the ruins.

Anchor the train, guide and animals to fixed sites. Derive their motions from elapsed ride time. Keep the bird’s bill close to a flower as its wings beat and pivot the llama’s neck low enough for it to crop the grass. Blend the full view into the next bend using the direction of travel. Keep a steady rear chase when the rider prefers reduced motion.

## Marina Bay Night (#2160)

Rider feedback #913 praises the original night world. Its class street module already has a lit skyline, three leaning hotel towers and the SkyPark. Retain that palette and the open view across the water. The race route places its landmarks at fixed positions around the bay. The original seven-stage GCN class is Fast Paced Cadence Variations.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Bayfront promenade, 0.08 km | Real 01, 06, 10 and 14. Games 01 and 02. | Warm windows run up three curved towers to the cantilevered SkyPark. A low river boat passes through the hotel reflections. The lamp posts, runners and palms leave the opening view clear. |
| Merlion Park, 1.84 km | Real 06, 07 and 11. Games 02 and 05. | Water spills from the mouth of the white Merlion into the bay. Follow the droplets to the splash beyond the wave plinth and the lit steps, with the downtown reflections behind. |
| Esplanade shore, 3.62 km | Real 03, 06, 07 and 12. Games 01 and 04. | Two roofs of golden triangular sunshades rise over a glass lobby. The lights of the outdoor stage sweep under a separate white canopy. The glass sphere in real 12 sits across the water. |
| Helix Bridge and lotus, 5.36 km | Real 02, 04, 05 and 14. Games 03–05. | Two steel spirals wind in opposite directions around an open deck. Moving blue lights lead past the lookout on the water side towards the ten petals of the ArtScience Museum. |
| Supertree Grove, 7.58 km | Real 08–09. Games 03–05. | The planted trunks broaden into two layers of branches and luminous crowns. The OCBC Skyway curves between them on fine suspension cables. The lighting shifts with the ride clock. |
| Flyer and light show, 10.12 km | Real 01, 03, 10, 13 and 15. Games 01–02 and 04. | Twenty-eight level glass capsules circle the Flyer. Light catches the paired rims, the spokes and the hub. A lit platform anchors the supports to the ground, with beams over the bay. |

Use Caribana’s fixed skyline and merged window strips for the CBD, and tint their broken reflections on the water plane. Keep the Helix Bridge spirals and lotus geometry separate from the skyline. [Photographs and structure studies](../../../worlds/marinabay/SOURCES.md#rider-view-study) give the scale of the six views.

Keep the original centreline, grades, paving height, stage boundaries and sky. Frame each stop with a moving sightline that follows the bend. The approach and departure ease back into the ordinary chase. Keep both sides of the camera path free of large fixtures. Place both Helix spirals outside the rideable width where they cross deck height. Step the platforms down to the water.

Batch the fixed architecture, railings, garden branches and light strips in the course model. Keep the existing five textures. Crop each pedestrian group to a single cell of the visitor atlas. Use the same race time for a runner’s legs, the river boat, spray, the stage lighting, the bridge lights and the rotating wheel. Keep capsules level as the wheel turns. Reuse the meshes each frame, and release the geometry, instance buffers, materials and textures on exit.

## Marrakech Medina (#2161)

Use the original Fast Fitness: High Cadence 30 intervals to determine stage length. The race leaves the square for the spice and lantern souks and returns past the ramparts. The existing class registry supplies its warm dusk palette, gentle bends and flat sprint profile. Give the square depth through a fixed Koutoubia silhouette, a nearer tier of roof terraces and the stalls and passersby closest to the rider.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Jemaa el-Fnaa at dusk, 0.08 km | Real 01, 03–06 and 14. Games 01–03. Archnet and UNESCO via the source notes. | Koutoubia’s green tile band and gold spheres clear the palm crowns. A server raises a teapot beside the terraced café, with the stone approach open ahead. |
| Night grill stalls, 2.16 km | Real 01–06. Games 01 and 03. See the night-market photo studies. | Glowing bulbs pick out white sleeves, a curling number sign and skewers over the coals. A cook fans the grill below a drift of smoke. |
| Spice and juice market, 4.32 km | Real 02, 11–12. Games 01 and 04. See the juice and spice cart reference notes. | A donkey walks along the shoulder pulling a loaded green cart on turning wheels. Across the lane, rows of citrus and scarlet pomegranates rise above a spoked juice wagon. |
| Souk Semmarine, 6.68 km | Real 07–10 and 15. Games 01 and 05. See the souk photo study. | Reed light stripes geometric rugs, paired slippers and clusters of swinging brass lamps. A moped passes the rider on the edge of the lane. |
| Musicians and performers, 9.24 km | Real 01–04 and 09. Games 02–03. See the square photo essay. | A half-ring of listeners on the edge of a red carpet watches a seated pipe player and drummer. A painted snake rises from a woven basket. |
| Ramparts and café terraces, 12.24 km | Real 04–06 and 13–15. Games 02, 04 and 05. See the Agnaou elevation and stork photography. | A stork opens black-tipped wings on the red wall. Layered stone bands surround the horseshoe opening, with a rooftop café, palms and the pale Atlas beyond. |

Adapt Caribana’s baked occlusion and bounded moving foreground. Alternate sun-warmed lime plaster, darker patched areas and small pools of pierced light along the souk passage. Batch reed slats, hanging goods and roof silhouettes. Use a bounded set of smoke planes, a moving scooter and foreground musicians. Course geometry, materials, images and animation buffers follow the renderer lifetime. Reference credits are in docs/worlds/marrakech/SOURCES.md. The issue-title search returned #2161.

**Square and grill aisle.** Frame the shaft above the open side of the plaza. Separate its lit stone tiers with a tiled band, dome and small metal finials. Layer palms, rooftop dining, table lamps and individual grill canopies toward the rider. The teapot and fan follow the elbows of two fictional vendors. Read their poses and place billows from the same ride clock, including on pause and on a direct jump to a landmark. Use station-based phases for steam so the nearest row can recycle behind the camera without making the distant plumes flicker.

**Spices and Semmarine.** Separate the green juice wagon and spice cones from a clear lane for the loaded donkey cart. Articulate its hooves in a four-beat walk. Rotate the paired wheels in proportion to travel over the pavement. In the covered passage, overlap rugs, ordered rows of slippers and strands of brass lamps below the lattice. Keep one light cluster on a high swinging pivot. Give the scooter a companion so a passed vehicle can be recycled behind the rider. Aim relative to the road tangent at every scene and ease the view back onto the lane. This avoids swinging around when the rider passes the previous point of interest at 6,712 m.

**Halqa and ramparts.** Leave the circle of listeners open towards the road. Give the players distinct silhouettes and work the pipe and drum from their arm joints. The woven basket contains a painted snake prop. Use the Agnaou elevation for the arched opening, blue-grey stone courses, corner reliefs and cornice. Widen and straighten the passage for the race. Above it, black primary feathers spread apart against the pale sky as a white stork tends its nest. All moving objects live with the course and follow elapsed ride time.

## Mardi Gras, New Orleans (#2159)

The original class assignment at commit a881e993d pairs this world with GCN Training’s Ride to the Beat. A later change (480826a71) moved that class to Miami Neon Nights. Restore its original 25-stage plan for the separate New Orleans race and preserve the existing Miami assignment. Carry the World Ride dusk palette and gentle avenue turns into the Garden District and Canal Street. The costume and vehicle designs are original.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| St. Charles streetcar, 0.08 km | Real 05, 09 and 12. Games 03 and 05. | An olive-green Perley Thomas car runs along the grassy neutral ground under overhead wire and arching live oaks. |
| Garden District mansions, 1.56 km | Real 05, 09 and 12. Games 03 and 04. | Painted porch columns, iron fencing and purple, green and gold bunting line the avenue. Bead strings hang from oak branches. |
| School brass band, 3.18 km | Real 03, 08 and 14. Games 01 and 05. | White plumes and bright sousaphone bells rise behind paired snare drummers. The crowd follows the band from ladders behind barricades. |
| Masked krewe float, 4.74 km | Real 01, 02, 06, 07 and 11. Games 01 and 02. | An original painted jester float with a raised deck rolls between spectators. Masked riders reach out and bright throws fall from the deck. |
| Flambeaux procession, 6.24 km | Real 03, 10, 13 and 14. Games 02 and 05. | Torchlight catches the dancers, metallic costume trim and cups and beads on the asphalt as dusk deepens. |
| Canal Street finish, 7.96 km | Real 01, 04, 13 and 15. Games 01, 03 and 04. | Families fill the iron-lace galleries and the street behind the final float. Warm shop windows and street lamps frame the finish. |

Use Caribana’s bounded parade animation and repeated crowd geometry. Place the St. Charles streetcar on a separate grassy track, with a trolley pole and a shared overhead wire. Keep the band’s instrument silhouettes and float deck moving independently, linked to race time. Bake iron gallery shadows and small throws along the kerb. Release course-owned textures, geometry and materials on exit. Reference credits are in docs/worlds/mardigras/SOURCES.md.

### From the neutral ground to Canal

Keep the class and centreline intact. Compress the neighbourhoods as a progression through the evening. Put the streetcar in the opening section before parade time. Widen the grass, move lamps and planters clear of the rails and give the parade its own lane on the left. A ladder and its crowd should be on the same side of a barrier.

| Distance | Rider view |
| --- | --- |
| 80 m | A round-roofed olive car approaches beneath a braced span wire. Lit windows sit between iron-red doors. |
| 1,560 m | Look between the spreading oaks at a double gallery, with beads in the branches, dark shutters and a stair rising behind the fence. |
| 3,180 m | A drum major leads a marching band in staggered rows. Show the high step, snare sticks and sousaphone bells in silhouette. |
| 4,740 m | The masked krewe tosses beads from a jester float. Show a tiered skirt, painted trim, clusters of flowers, a visible undercarriage and light on the pavement. |
| 6,240 m | Carriers lift the flambeaux above the dancers. Flicker on the backplates and on the road beneath them follows the same clock. |
| 6,800 to 7,600 m | Pass below the expressway, look across the steps to the column at Harmony Circle and pass the reviewing stand at Gallier Hall. |
| 7,960 m | A second float reaches the iron galleries, shopfronts and palms at Canal Street. |

Build the road, wires, houses, galleries, civic landmarks and curbside debris in Blender. Reuse the existing texture sheets for small cutouts, painted scenery and parade artwork. Give the moving parade its own geometry. Instance the moving parts, use a bounded set of actors around each stop and release every resource with the world. Compute movement from elapsed ride time so that seeking and pausing need no simulation history. Ease camera angles in and out over distance, keeping the bike in view through each pass. See the [photographic references](../../../worlds/mardigras/README.md#st-charles-at-dusk).

## Mauna Kea (#2162)

The original 60 Minutes of Brutal Power intervals set the distance of each stage. Place the Onizuka visitor stop at 2,800 m and the summit at 4,207 m. Use a distance-dependent background grade plus the resistance deviation within each section, preserving both landmarks' elevations. Preserve the 4WD gravel transition and the return to black tarmac near the observatories.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Saddle Road lava fields, 0.08 km | Real 06–07 and 11. Games 01 and 04. | Black lava hummocks and pale grass border the yellow-lined tarmac. Mauna Loa forms a broad, low shoulder behind the saddle. |
| Māmane woodland, 4.42 km | Real 04–07. Games 04–05. | Twisted māmane trunks and sparse grey-green crowns give way to an increasingly open hillside. Cloud drifts across the lower switchbacks. |
| Onizuka visitor station, 8.98 km | Real 04–05. Games 01 and 03. | A stone visitor building, silversword rosettes, cones and a four-wheel-drive sign mark the transition to the unpaved climbing road at 2,800 m. |
| Cinder switchbacks, 14.74 km | Real 03, 09, 13–14. Games 02–03 and 05. | The gravel road cuts into bare red and ochre cones. A service vehicle climbs the next bend, with the low cloud deck visible beyond it. |
| Observatory ridge, 21.96 km | Real 01–02, 08–11. Games 01–03. | Two Keck domes, Subaru’s cylindrical enclosure and Gemini’s silver segmented dome stand on the ridge. Dark access shutters and platforms interrupt the pale metal shells. |
| Summit at sunset, 25.24 km | Real 09–15. Games 01 and 03. | The high paved road passes a summit altitude marker. Orange light crosses the domes and catches the cloud tops below the ridge. |

Keep the observatories at fixed ridge positions like Caribana’s CN Tower. Use stepped volcanic material bands, baked underside shade and a layered cloud horizon. Separate moving enclosures from their fixed telescope buildings. The vehicle, enclosure and cloud drift use race time, and their geometry and materials belong to the course renderer. The photographic and game credits are in docs/worlds/maunakea/SOURCES.md. The issue-title search returned #2162.

Use the [photographic study and six views](../../../worlds/maunakea/scenery/README.md) for roadside scale and framing. Separate the access crossing from the gravel turnoff. Build the visitor apron beside the rising grade and put a standing ranger on its lip, clear of both lanes. Layer the gravel cut in the direction of travel. Mark the upper road with reflectors and cable posts. Distinguish Subaru’s upright shutters, the white Keck pair, the low row of dishes, CFHT and the rotating Gemini shell by profile. Group the observatories around the two upper bends for the ride.

Draw moving details on the same clock as the cloud bank. Pivot each wing at the shoulder, each loader arm at the chassis and each cup around a common vertical shaft. Close the shutters over the aperture independently of the building. Keep the camera aimed along the grade, bringing each landmark into view before the rider reaches it. Hold the normal rear chase and all poses in reduced motion.

## La Mercè, Barcelona (#2163)

The course condenses the festival into a warm September evening. Use the [rider view study](../../../worlds/merce/SOURCES.md#rider-view-study) alongside the references below. The final display recalls the return of the Magic Fountain for the 2025 piromusical. The HUD, camera and scene follow the same physical course distance. Load festival materials on race entry.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Via Laietana, 0.08 km | Real 01, 05–07. Games 01 and 03. | A gold flag with four red stripes ripples over the avenue. A cycle strip and arched ground floors lead past a corner tower. |
| Gegants and capgrossos, 2.24 km | Real 09–12. Games 01 and 04. | Behind the capgrossos, a pair of giants turn in a red barretina and a fringed shawl. Their carriers step beneath the hems. |
| Correfoc, 4.58 km | Real 02–04 and 14–15. Games 02 and 05. | Hooded runners gather under a curved lamp. Sparks from a blue dragon trail into the smoke and cast amber light across the paving. |
| Plaça Sant Jaume, 6.76 km | Real 08–09. Games 01 and 04. | A red-shirted tower rises above the pinya. A hand goes up at the top between the columned Ajuntament and the tiled dome of the Palau. |
| Cathedral and Gothic Quarter, 9.32 km | Real 06–07 and 13. Games 02–03. | The lane opens onto the Cathedral steps. A circle of dancers joins hands below the pointed portal and central spire. |
| Piromusical finale, 12.26 km | Real 02, 05 and 14–15. Games 03 and 05. | Coloured jets rise around the Magic Fountain. Fireworks and a fan of searchlights spread above the Palau Nacional. |

Draw the giants as hollow costumes with feet beneath the hems. Give each turn enough clearance beyond the kerb for the widest part of the costume. In Plaça Sant Jaume build a four-person base above the crowd and continue in fours before the small upper group. The enxaneta lifts a hand in the aleta. The sardana joins hands at shoulder level and lowers them together. Use the same race clock for the banner, dancers, salute and fountain jets. With reduced motion use the opening poses. Ease back onto the riding line while each landmark is still ahead.

Keep the Cathedral, civic buildings and the Montjuïc ridge fixed in course coordinates. Batch the barriers, spectators and balconies into visibility sections. Paint recess shade, joints and worn gutters into the local stone and tarmac. Vary seated children, raised phones, clothing and flag placement along the barriers. Animate the giants and bounded pools of sparks and fireworks on race time. The renderer owns and releases the textures, materials, geometry and buffers. Measure the moving rider after assets load on both stretches recorded above. Credits are in docs/worlds/merce/SOURCES.md. A GitHub title search for La Mercè returned #2163.

## Miami Neon Nights (#2164)

The existing class already rides a wet boulevard, with Atlantic surf on the left, neon hotels on the right and traffic at the kerb. Its repeated street uses invented hotel names. Keep the orientation and Ride to the Beat’s original intervals. Give the race six fixed landmarks through the maps API, native course assets and a route-scoped renderer. Commit 480826a71 records the class assignment. The original class entry and music stay available.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Colony Hotel and Ocean Drive, 0.08 km | Real 01–03 and 06. Games 02–03. | An inverted blue T spells COLONY above HOTEL. Double doors swing below curved brows, and the neighbouring red façade breaks up the cool reflections on wet pavement. |
| Carlyle sidewalk cafés, 1.44 km | Real 04–05, 09–11 and 14. Games 02–03. | Three mint flutes rise beside curved glass over the Carlyle terrace. A couple shares an umbrella beside citrus canopies, candlelit tables and diners. |
| Ocean Drive cruisers, 2.88 km | Real 06–08, 11 and 15. Games 02 and 04. | A coral convertible cruises past a parked yellow and cream classic. White sidewalls roll beneath chrome strips and red reflections trail the tail lamps. |
| Lummus Park beach, 4.36 km | Real 01, 06 and 13–14. Games 01 and 05. | The path turns under amber lamps. A flag moves over a round pink lifeguard cabin on braced legs, with a railed sun deck above moonlit surf. |
| Breakwater neon frontage, 6.04 km | Real 01–05, 07–08 and 10. Games 02–03. | The Breakwater’s tall electric-blue sign rises between pink stepped wings. A fan turns above the terrace and steam curls up from a dish by the kerb. |
| Brickell across the bay, 8.06 km | Real 07–08 and 12. Games 01, 03 and 05. | The boulevard opens onto a lit bridge and towers across the bay. The observation wheel turns above rippled reflections, keeping each passenger cabin level. |

Use the Colony’s central blade, Breakwater’s steps and the Carlyle’s curved corner as the foreground equivalents of Caribana’s recognisable skyline. Put separate rows of umbrellas, palm trunks, beach furniture and surf between the rider and the horizon. Tie the wet streaks to their hotel signs and break them up with asphalt grain. Batch static detail into roadside sections, with fixed buildings and bounded moving car, surf and steam geometry. Release all owned geometry, materials and textures on leaving. Measure the submitted frames through Colony and Breakwater after warm-up. Credits are in docs/worlds/miami/SOURCES.md. The Miami title search returned #2164.

**Ocean Drive.** Riders look right towards original, dimensional façades with legible street-facing signs. Model the Colony’s stepped vertical pier, continuous rounded brows and glazed, hinged doors at the warm lobby. Contrast those blues with red reflections off the next block. At the Carlyle, carry the mint bands around the glass corner and keep the pink name below the three uprights. Leave a promenade between the tables and yellow kerb for two original pedestrians under one umbrella. Give the walkers offset steps and opposing arms. Ease the view back to the road before the rider passes a landmark.

**Park and traffic.** Leave space on the traffic side for a one-way moving convertible outside the rider envelope. Match tyre angle to travel, place a driver behind the screen and echo the rear lamps on the dark road. Light the parked yellow and white classic below green neon. Across the boulevard, open a sightline from the curving path to a candy-coloured round guard tower, with external steps, a continuous rail, shaded glass and a moving pennant. Catch the light on foam beyond the deck.

**From the terrace to the bay.** Step back the hotel wings under the blue central Breakwater pylon. Add a rotating fan on the covered terrace and wisps of steam above a table next to the umbrellas. Across a compressed stretch of water place a violet-lit causeway, layered glass towers with individual crowns and an observation wheel. Keep the A-frame at rest and the 42 cabins upright as the wheel turns once per three minutes of ride time. Leave a gap in the palms for this view.

## Moab Slickrock (#2165)

See [From the Colorado to the La Sals](../../../worlds/moab/README.md#from-the-colorado-to-the-la-sals) for photo studies and scale. Place the bridge above the water and the path on the riverbank. Put both Windows in one stone fin with a projecting nose. Keep the mountain bikes on the marked slickrock and lead the road past the ranch to the near rim of the bowl. Ease out of each landmark view before the camera would turn back.

The legacy scene supplies fierce sunlight and a winding road. The race catalogue lacks the native map and the six fixed views. Assemble a class-length interpretation of the Highway 128 and Arches landscapes. Keep the original Hurt Locker intervals and bend rhythm. Load the course from the maps API through the native world loader at race entry.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Highway 128 river canyon, 0.08 km | Real 01–02, 04–06 and 10. Games 01 and 03. | A tandem kayak crosses reflected cliff light beneath the steel spans near Lions Park. A narrow cycle path follows Highway 128 along the Colorado. |
| Slickrock trailhead, 2.18 km | Real 03, 10–11 and 13. Games 02 and 05. | Two mountain bikers follow white paint dashes over a rose sandstone dome. A trail map and a brown arrow mark the turn. |
| Balanced Rock and fins, 4.32 km | Real 08–09 and 13. Games 01 and 03. | A dark, tilted cap rests on the lighter neck of Balanced Rock beside the deep clefts of a neighboring fin. |
| The Windows, 6.52 km | Real 03, 13–15. Games 02, 04 and 05. | Two openings share one thick fin. A stone staircase climbs to North Window, with Turret Arch beyond it. |
| Delicate Arch bowl, 9.24 km | Real 07, 12 and 14. Games 03–04. | Above a scooped bowl, a slender leg and a heavy buttress support Delicate Arch. A pale ledge edges the red crown. |
| La Sal overlook, 12.28 km | Real 01, 06–08 and 10–12. Games 01, 04 and 05. | Snow streaks the high La Sal ridges above violet foothills. A stone overlook opens beyond the last banks of juniper and yucca. |

Anchor the rock formations in course coordinates and the La Sal skyline in the distance. Give each arch genuine open space under its lintel and asymmetric supports. Separate the bedding and vertical joints in Wingate walls from wind-carved Navajo domes. Bake recess shade into the geometry and use trail riders, rotating wheels, kayak strokes, river ripples and dust on the race clock. Release all scene resources when the rider leaves. Compare the opening and the busiest landmark against Caribana’s submitted-frame benchmark. Commit a3b75bcdf restored all 15 real photographs, five game views and the credits in docs/worlds/moab/SOURCES.md. The Moab title search returned #2165.

## Monaco Street Circuit (#2166)

Keep the 22 stages of Non-Stop Sprinting, the three-second offset and the original 30-degree bend rhythm. Build the kerbs, pit paint and gallery from the road samples.

Use the [photo study and six rider views](../../../worlds/monaco/scenery/README.md) to stage this compressed harbour ride. The Yacht Club and its ferry frame Port Hercule. Assemble the Tabac stand from blue terraces, fans and silver stairs. At the Casino, model the canopy and flanking towers in relief around a working clock. Open the left side of the Louis II tunnel to the water between piers. An overhead timer, starter box and staggered grid mark the pit straight. End with a view of the palace across the quay.

Sample moving parts from elapsed ride time. Use a single transform for each boat, including its fittings, and show the time on the gantry in whole seconds. Keep the skiff behind the tunnel piers and the safety car to the left of the rider. Draw the moving foreground only in the corresponding stretch. Freeze the motion and follow the road directly in reduced motion. Blend the normal chase towards a point that advances with the rider to avoid looking back at a fixed target. Leave the centreline samples and all class stages intact.

| Rider view | Real and game references | What the rider sees on Low |
| --- | --- | --- |
| Port Hercule quay, 0.08 km | Real 01, 07, 09–10. Games 01–03. | Rows of white stern-to superyachts rise behind Armco on the harbour straight. Dark decks, glazing and masts stand out against Mediterranean blue water. |
| Tabac grandstands, 1.62 km | Real 02, 04 and 08. Games 01–02 and 05. | Steep blue seats step up from the catch fencing, filled with fans. Red and white kerbs round the bend and the grey barriers follow the grade. |
| Casino Square, 3.22 km | Real 10–11, 14–15. Games 02–03. | The casino’s symmetrical towers, clock and copper-green roofline rise over palms and the fountain garden. Pastel balconies climb the hill behind them. |
| Fairmont tunnel, 4.86 km | Real 12 and 14. Games 02 and 04. | Strip lighting picks out the curving tunnel roof, panel joints and sponsor boards. A bright exit reveals the sea beyond the dark racing line. |
| Race-weekend pit lane, 6.54 km | Real 01–06 and 13. Games 01, 02 and 05. | An amber-lit safety car approaches a marshal post beside the pit garages. Road paint and pit markings stay flush to the grade. |
| Monaco-Ville and the Palace, 9.32 km | Real 07, 09–10 and 15. Games 03–05. | The final waterfront bends open a sightline to the Prince’s Palace on the rock. Stern terraces and palm crowns frame the pastel town across the harbour. |

Keep the rock, the pastel hillside and the casino fixed beyond the close racing line. Give the yachts stepped deckhouses, transoms and masts, and give the tunnel true interior space and a visible exit. Use sectioned Armco, batched seating, baked shadow and bounded ride-clock motion for the waterline, fountain and safety car. Release the course resources when the rider leaves. Use the submitted frames at the opening and the pits for the Caribana performance comparison. Credits are in docs/worlds/monaco/SOURCES.md. The Monaco title search returned #2166.

## Montmartre (#2167)

Rider feedback in #917 asks that the existing golden-afternoon look and feel be kept. Iteration 026 corrected paint that sank below the cobbles on steep ramps. The class already has café terraces, easels and domes. Give the race catalogue the same class-length route, carry the paint over the actual road triangles, and model the individual corners from their credited photographs.

| Rider view | References | Design |
| --- | --- | --- |
| Le Consulat corner, 0.08 km | Real 01–02, 08. Games 02–03. | Red café awnings follow the narrow wedge of Le Consulat. Bistro tables, woven chairs and green lamps frame a glimpse of the domes above the cobbles. |
| La Maison Rose, 1.58 km | Real 03–04, 09–10, 13. Games 03 and 05. | Pink stucco, deep green shutters and the sloping rue de l’Abreuvoir identify La Maison Rose. A stone gutter and short bollards turn with the lane. |
| Clos Montmartre and Au Lapin Agile, 2.91 km | Real 05, 09–10, 12. Games 03 and 05. | Terraced vines and ivy rise above the garden wall opposite the cabaret’s green paling and ochre sign. Golden light catches the upper leaves. |
| Place du Tertre, 4.38 km | Real 07–08, 14. Games 01 and 03. | Painters lift their brushes beside tilted canvases and parasols. Red and green terrace awnings lead back into the lane beyond the square. |
| Rue Foyatier, 6.02 km | Real 03, 10–11, 15. Games 02 and 05. | Stone steps and twin iron rails climb beside the steep street. WATTZUP and VAS-Y follow the pavés, with a Wallace fountain and a green Métro entrance at street level. |
| Sacré-Cœur, 7.91 km | Real 01, 06 and 15. Games 01–02 and 04. | The tall central dome and smaller white domes of Sacré-Cœur rise beyond the rooftops. The nearest stone courses and cornices stay warm in the low sun. |

Give the uphill approaches as much attention as the six views. Let shutters, chimney pots, zinc roofs, stone gutters and dark garden walls break up the repeated lengths of street. Leave clear space for riders, especially when the camera turns. Fade each turn out on the approach and follow the road throughout with reduced motion. Keep the golden afternoon with cooler shadows in the narrow lanes.

- **Le Consulat and rue de l’Abreuvoir.** Face both façades towards approaching riders. On the café wedge, pull the awning forward over the terrace. The waiter steps with the tray level. At the lower pink corner, fit green shutters and window boxes above the seated accordion player. His left hand opens and closes the bellows.
- **The Clos and Place du Tertre.** Show vine rows climbing the bank behind a picker lifting a yellow pail. A curving line of green and yellow pickets marks the opposite cabaret. Bring the easels forward under separate parasols. Put an open paintbox and portraits within reach, with the artist’s brush facing the canvas.
- **Rue Foyatier.** Beside the stair flights, independent cars ride twin tracks on the same slope, with level floors and a short hold at each end. Put the fountain’s stream beneath a green domed cap. The glazed Abbesses entrance here and the fountain are deliberate neighbours in this compressed ride.
- **Sacré-Cœur.** Step back the portico, paired domes, main drum and tower in depth. Let the view open onto the terrace past a waving tricolour. The glimpse at the café recalls this hilltop across the cut between neighbourhoods.

Batch fixed forms, update only nearby moving parts on ride time and release geometry, textures and materials on exit. Compare the lower lanes and painters’ square to Caribana’s submitted frames. [Photographs, drawings and field details](../../../worlds/montmartre/SOURCES.md#rider-view-study) guide the scenery.

## Montreal Jazz Fest (#2168)

Preserve the festival look praised in #909 and recorded in iteration 001. The class scene already has summer dusk, saxophone banners, festoons and live stages. Its opening capture records a dark street, uniform lit windows and thin rows of people. Keep the street legible, break up lit windows by floor and build pockets of varied spectators around the stage. Expose the original class through the race catalogue.

| Rider view | References | Design |
| --- | --- | --- |
| Rue Sainte-Catherine, 0.08 km | Real 01, 08 and 13. Games 01 and 03. | A street brass duo plays beside the terrace. The trombonist reaches along the slide under warm festoons and saxophone banners. Stone cornices and stepped glass towers break up the evening skyline. |
| Place des Festivals main stage, 1.76 km | Real 03–07 and 10. Games 02–03. | Tall colour screens and curved speaker arrays frame the players on a raised stage. Drumsticks alternate in the violet light while fans move along the front rail. |
| Place des Arts and fountain court, 3.31 km | Real 01, 04, 09 and 15. Games 02 and 04. | Rows of red and white jets lead to a burst of nine taller sprays. Bent white light masts and pale steps frame a curved theatre colonnade above the dark plaza. |
| Village pink-ball canopy, 4.89 km | Real 02, 08 and 13. Games 03–04. | Rose and berry beads sag over awnings and docked bicycles. Near the rainbow fins of Beaudry station a breeze moves one strand against the older façades. |
| Food kiosks and summer terrasses, 6.77 km | Real 05–06, 11–12 and 14. Games 02–03. | Steam curls above the poutine counter beside wine-red tablecloths, white chairs and a blue Métro entrance. A smaller stage plays beyond the queues. |
| Mount Royal cross street, 9.12 km | Real 01, 04, 08, 12 and 15. Games 01 and 05. | Between glass offices, the clock at the Roddick Gates ticks beside the path to a green cupola. A white lattice cross stands above the wooded ridge at dusk. |

Use the class’s four-degree bends over 300 m, broad plaza openings and restrained gradients. Separate the fixed Mount Royal silhouette from near shop façades, stage steelwork and overhead strings. Animate band gestures, crowd poses and fountain jets on the ride clock. Batch rows of spectators and pink balls, cull street sections and release textures and instances when the rider leaves. Compare the opening and main-stage sections to Caribana’s tablet measurements. Street geometry and light are based on the credited material in docs/worlds/montreal/SOURCES.md.

**Street and stage.** Keep the route and rider lane fixed. Aim from the rider’s heading and ease the turn in and out with distance so the camera never chases a landmark behind the bike. Carry the street’s lit fabric across sections, with pairs of red dots at entrances. Put observers behind the curb in small groups. On the apron, separate the drums from the standing players and keep the musicians in front of the lit backline. The slide hand follows its brace, the snare sticks alternate and spectators sway. Use the existing ride clock and a fixed pose under reduced motion. Inspect the first street and final hill in both catalogue crops.

**Fountain and Village.** This is a summer montage across different periods. Stage and fountains appear in separate views, as the court normally switches uses. Compress the fountain into two nine-row fans of 113 outlets and a central group of nine white jets. Draw the 150 red, 76 white and nine larger sprays in batches. The Village passage takes its palette from the historic pink installation, leaving gaps to see brick cornices and a sheltered station entrance. Use a small angular motion about the cable for the foreground strand.

**Terrasses and Mount Royal.** Put the serving hatch, plated fries and steam on the left, with a queue clear of the lane and a smaller concert opposite. Leave an open diagonal from the final corner through the Roddick Gates to the cupola and wooded ridge. Separate the near clock face and its moving hand from the more distant luminous cross. This condensed view combines several places. It does not recreate the precise skyline seen from a single intersection.

## Mont Royal (#2169)

Refer to [Two views from the mountain](../../../worlds/montroyal/README.md#two-views-from-the-mountain) for the east and downtown sightlines. Keep the camera above the player and ease into each view. Separate the shoreline from the pavilion, the cross from the surrounding trees and the nearest rooftops from the river. Preserve every stage and road sample.

The existing class supplies the workout and forty-degree bends, while the shared street scene provides its surroundings. The race needs an autumn park, identifiable lake and summit, and depth between the terrace and downtown. Fit the existing work and recovery stages to repeated efforts on the mountain rather than stretching a single summit to the full workout length.

| Rider view | References | Design |
| --- | --- | --- |
| Voie Camillien-Houde, 0.08 km | Real 01–05 and 07. Games 02–03. | Paired club riders pedal uphill beside white posts and a painted cycle stencil. Maples shade the twin yellow lines on Camillien-Houde. |
| Camillien-Houde hairpin, 4.42 km | Real 01–04, 06 and 09. Games 01–03. | Cyclists round a limestone cut under mesh fences and curved lamp arms. Beyond the turn the eastern lookout faces the Olympic mast. |
| Olmsted Road, 8.19 km | Real 04, 06, 08–09 and 14. Games 01 and 04. | A runner passes a switchback staircase on the pale gravel of Chemin Olmsted. Irregular gaps in the canopy light the path. |
| Lac aux Castors, 13.03 km | Real 06, 09, 13–14. Games 01 and 05. | Model sailboats pass a glass pavilion with a white folded roof and red screens. Bright streaks cross the water between the boats and the shore. |
| Croix du mont Royal, 18.64 km | Real 06, 09, 12 and 14. Games 01 and 04. | A walker approaches the flared base of the summit cross. Silver latticework and a line of warm lights rise above the trees. |
| Belvédère Kondiaronk, 24.56 km | Real 10–11 and 15. Games 02 and 05. | Four flags move in front of the chalet arcade. Curved stone rails frame downtown, the Place Ville Marie beacon and the river below. |

Construct the hairpin, bike-lane edges, rail posts and rock cuts against the road samples. Use distinct maple, oak and birch silhouettes. Leave openings through the trees at the lake, the steel cross and the lookout. Fix the skyline, river and bridge behind the stone terrace. Drive wheels, pedals, runners, ripples, sails, walkers, flags and the rotating beacon from ride time. Respect pause and reduced motion. Section and reuse foliage and rail geometry, keep the distant skyline inexpensive and dispose of all resources on exit. Compare the club climb and the lookout approach to Caribana. Credits are in docs/worlds/montroyal/SOURCES.md. The Mont Royal title search returned #2169.

## Mount Washington Auto Road (#2170)

The class supplies the original workout, 45-degree bends and resistance-driven climbs. Its shared roadside scene lacks a grade-aligned rack railway and the changes in vegetation and exposure that make this ascent identifiable. Fit the physical climb to the class distance, leaving the outer drops open and steepening the final wall.

| Rider view | References | Design |
| --- | --- | --- |
| Auto Road forest gate, 0.08 km | Real 03–04, 07 and 11. Games 01 and 05. | Mile posts and a timber entrance sign frame a narrow patched road. Autumn hardwoods give way to dense spruce up the climb. |
| Gravel shoulder and krummholz, 3.62 km | Real 03–07. Games 01–02 and 05. | Worn asphalt breaks into gravel along an exposed bend. Wind-stunted firs lean beside the unguarded drop. |
| Great Gulf treeline break, 6.37 km | Real 01, 03–04, 08 and 12. Games 02–04. | Low shrubs give way to lichen-covered talus. The Great Gulf falls away beneath the long silhouettes of Adams and Madison. |
| Cog Railway trestle, 8.49 km | Real 08, 11 and 13–14. Games 03 and 05. | The steam locomotive pushes a red passenger coach up an inclined rack railway. The plume drifts across the timber trestle. |
| Cloud bank above treeline, 10.32 km | Real 02, 08–10, 12 and 15. Games 01 and 04. | Wind drives broken cloud over the road. Roadside cairns and rime pick out the edge at the entrance to the fog. |
| Sherman Adams summit, 12.31 km | Real 01–02 and 08–10. Games 02–05. | Spectators ring cowbells at the final steep wall below the visitor centre. The cylindrical observatory tower and low stone Tip-Top House stand above the boulder field. |

Anchor the Presidential Range behind a steep Great Gulf. Keep the road free of guardrails, weather the shoulder, step from deciduous canopies to spruce to krummholz and end with low talus. Align the cog locomotive, coach and trestle to the same inclined track. Shape the Sherman Adams building, instrument tower and Tip-Top House separately. Bound steam, cloud and spectator motion by visibility and drive it with race time. Section static detail and release course resources on exit. Compare the forest and summit to Caribana. Credits are in docs/worlds/mountwashington/SOURCES.md. The title search returned #2170.

Use the [photo study and six HUD views](../../../worlds/mountwashington/scenery/README.md) to stage an early autumn climb. The toll cottage and the radiator stop sit on short level cuts into the slope. A narrow yellow stripe and white edges pick out the road above treeline. Keep the gravel on the verges and in the turnouts. The photograph of the Presidential Range must meet a continuous mountainside across the whole Great Gulf view.

On the approach, look towards a point ahead of the rider that advances along the bend. Hold a constant horizontal following distance in reduced motion. Follow the grade with the bike right of centre, and seat both wheels on the 25 mm pavement. Keep an opening above the route panel for the back wheel.

Build the trestle and align the train using the same position, pitch and bearing. Put the engine on the downhill side of the coach and turn the tender wheels by distance along the rack. Separate the cab steam and the stack exhaust. Combine rigid parts into single meshes around the moving pivots. Start the wind sensor at the tip of the mast, above the tilted solar panel. Drive the pennants, water, raven and propeller from the same ride clock as the train, cloud and bell. Hold all eight in reduced motion. Hide each group outside its stretch of road.

## Día de Muertos Parade (#2171)

Journey 7 keeps the 8 km Spicy Maximum Minute Efforts plan, all fifteen stages and the four-degree bends over 300 metres. The route brings several Mexico City celebrations together in one evening. Leave a clear racing lane between the crowds, the raised median and the procession.

| Rider view | References | Design |
| --- | --- | --- |
| Paseo de la Reforma, 0.08 km | Real 01–02, 12 and 14. Games 01–03. | A drummer raises a mallet beside beds of cempasúchil. Two bronze lions frame the gate to Chapultepec, with the lit Estela de Luz and glass towers behind them. |
| Giant catrinas, 1.44 km | Real 04–09. Games 02–03 and 05. | A giant Catrina wears a wide hat edged with flowers. Her sleeves swing above a painted crowd as the carrier turns inside a full skirt. |
| Monarch dancers, 2.68 km | Real 03–04, 08 and 13. Games 03–04. | Dancers raise the hems of orange skirts beside the open road. Pairs of white spots follow the black edges of their veined monarch wings. |
| Ángel de la Independencia, 3.96 km | Real 01–02, 05, 12 and 14. Games 01, 03 and 05. | A drum corps steps past the flower beds of the roundabout. A gilded Victory holds up a wreath on the violet column above broad steps and bronze figures. |
| Alebrije float and lowrider, 5.52 km | Real 06–07, 09–11 and 15. Games 02–04. | A finned alebrije rolls beside a lowrider. The dome of Bellas Artes and the stepped tower of the Latinoamericana mark the turn into the historic centre. |
| Papel picado at night, 7.47 km | Real 02, 05, 10–11, 13 and 15. Games 01–03. | Light shines through scalloped papel picado moving overhead. The arcade of the Zócalo frames candles and tiers of offerings. |

Build the gate, skyline, roundabout, stage and street in Blender. Seat each marching group and rolling cart relative to the local road, with the moving parts hinged at the shoulders, hips, axles and suspension cords. Keep the wings, skirts and painted masks legible from the side. Advance all movement from race time and hold the same poses during pause. Reduced motion uses a steady chase view and still props. Let the sightline travel ahead of the bicycle to avoid looking back as each group passes.

Share rigid geometry and materials, cull by distance, and release scene resources when the rider leaves. Compare the opening and alebrije procession to Caribana. [Street and costume references](../../../worlds/muertos/SOURCES.md) distinguish the annual events and their routes.

## Mulholland Drive (#2172)

The original class supplies the resistance and cadence intervals and its rolling 35-degree bends over 70 metres. Its shared street scene does not distinguish the basin from the Valley. Build a physical ridge with houses anchored on its slopes, a fixed skyline on the Los Angeles side and a separate low grid backed by mountains on the Valley side.

| Rider view | References | Design |
| --- | --- | --- |
| Ridge road and chaparral, 0.08 km | Real 01–04 and 10. Games 01, 03 and 05. | A red convertible follows the double yellow lines past a blue street sign. Sunlit yucca and low sage grow between the layers of the road cut. |
| Los Angeles basin, 2.63 km | Real 03, 05, 07 and 13. Games 02–04. | A coyote lifts its muzzle from the brush beside the pullout. A ribbon of concrete snakes through the hills below the downtown towers. |
| Modernist hillside houses, 5.19 km | Real 08–10 and 14. Games 02–04. | A shaded glass house rests on braces above the slope. The fan leaves of a palm flex above its drive as the sage moves near the road. |
| Hollywood Sign on Mount Lee, 8.27 km | Real 01, 06, 12 and 15. Games 01, 03 and 05. | A California quail raises its crest above the rocks. Beyond the bend, nine white letters step across the flank of Mount Lee below the aerials. |
| San Fernando Valley, 12.06 km | Real 03–05, 07 and 11. Games 02–05. | A plane crosses above the straight streets of the Valley. The near ridge drops past long studio roofs and an office tower to a blue mountain rim. |
| Scenic overlook, 16.42 km | Real 05–07, 10 and 12–14. Games 01–04. | A visitor turns a blue scope behind the rust-red rail. The cream arches of the Hollywood Bowl catch the last light below the terrace. |

Align the yellow lines, driveways, guardrails and viewing platforms with the changing grade. The Hollywood letters stand separately on Mount Lee below the mast. Use low sun, pale haze and distinct oak, palm and eucalyptus silhouettes. Give a passing roadster, an overlook visitor and a small group of wind-blown plants bounded motion on race time. Share roadside meshes, section the terrain and release loaded art on exit. Compare the ridge opening and the scenic overlook to Caribana. Credits are in docs/worlds/mulholland/SOURCES.md. The title search returned #2172.

Run the asphalt through alternating cuts and spurs. Bring the double yellow lines down to the level of the tyres. Shape warm bands of stone under the sage and pale yucca stalks and place a blue street blade near the first timber pole. Give the red convertible chrome trim, a driver, cream upholstery and four independently seated wheels. Let the wheels turn with distance along the bend. A second spur frames the downtown view. The coyote stands clear of the road there, sniffing and raising its muzzle above the rocks. Model the winding freeway below the pullout and carry the hills behind the existing skyline to hide the sides and base of the image. Turn the camera by easing a heading relative to the rider’s tangent. Use the ordinary forward view with the clock at zero for secondary motion under reduced motion.

Use steel braces, a thin roof projecting beyond shaded glazing and a terrace above the slope. Give the palm a skirt of older leaves and make the leaf tips move with the breeze. Keep the trunk planted. Cross the slope at Mount Lee with a pale trail below the antennas. Separate and step the nine signs along the ridge and put braces behind them. The lookout quail has a round body, a white rim around its dark bib and a curved plume above the beak. Anchor the feet while the head and crest move together. Below the first overlook, bring both carriageways to life. Cars travel in opposite directions along the curved concrete spans and disappear behind the terrain at the ends.

Open a view north over low white studio buildings and a single dark tower where the foothills meet the grid. Let a small unmarked plane bank in the distance above the Valley. Turn back to a southern view at the final terrace. Give it a stone base, low interpretive panel, rust-red rails and a blue viewing scope supported at both sides. Keep the visitor’s feet on the paving while their hands follow the eyepiece. Model the Hollywood Bowl as a family of nested pale arches set in a green hollow with radial seating below the lookout. Leave the ridge and the distant towers visible above it.

## Mur de Huy (#2173)

Follow the [photographic notes](../../../worlds/murdehuy/README.md#riding-the-chemin-des-chapelles) for the six numbered chapels, stone parapets, climbing terraces, three-span bridge and church forecourt. Build a near cable and moving cabin, a lower river and launch, and a fixed far bank so that successive layers move across one another when the camera turns. Animate the rider, flag, lift, boat, spectator and timing display from ride time. Freeze secondary movement on pause or in reduced motion. Keep the workout samples intact.

The 26-minute class returns to the climb over successive efforts. Fit each ascent and recovery to the interval profile. At the steep bend put the spectators behind grade-aligned barriers so the rider can see the pitch against the vertical posts.

| Rider view | References | Design |
| --- | --- | --- |
| Lower town, 0.08 km | Real 06, 09 and 10. Games 02 and 05. | Stepped brick houses and blue stone sills follow the rise. A club rider passes the enamel street plate and the steep hill warning. Flowering bushes hang over a garden wall. |
| Chemin des Chapelles, 2.34 km | Real 01, 04 and 08. Games 01 and 04. | Two stone columns support a low white arch beneath a hipped slate roof. A grille closes the recessed shrine beside a hedge and a red gate. The climbing cyclist passes the numbered chapel. |
| Steepest bend, 4.81 km | Real 02–05, 07 and 13. Games 01 and 05. | A Belgian flag flutters above the outside rail at the 26% bend. The blue stone marker and third chapel stand on the grassy bank. Climbing fans have chalked names and Huy on the road. |
| Meuse valley, 6.53 km | Real 14 and 15. Game 03. | A red and black cabin crosses the valley above a river launch and the three arches of Pont Roi Baudouin. Roofs climb from the quay to the collegiate church and the fort on its crag. |
| Wooded slope, 8.80 km | Real 03, 06, 07 and 12. Games 01 and 04. | Branching trunks and fresh leaves form a tunnel over the climb. The second rider passes bands of shadow, a stone retaining wall and the sign for the Saint-Joseph path. |
| Notre-Dame de la Sarte, 10.82 km | Real 01, 04 and 11. Games 02 and 05. | A dark arrival gantry and timing display mark the line. To the right, steps reach a pale arched porch beneath the brick gable, round windows and slate spire of Notre-Dame de la Sarte. A spectator claps behind the rail. |

Keep the citadel fixed above the river and give nearby chapels dimensional roofs, plinths and niches. Repeat the barrier pickets and share crowd geometry. Drive the cyclists, flags and spectators from elapsed race time. Release all course-owned geometry and materials on exit. Reference credits are in docs/worlds/murdehuy/SOURCES.md.

## Napa Vineyards (#2174)

Rider feedback in #915 singles out the existing world’s look and feel. Keep the low rolling Silverado Trail, warm afternoon and sightline to the winery tower, and capture the original ride at each position before changing it. Preserve the existing 18-degree bends over 130 metres and the cadence and resistance of Easy Riding.

| Rider view | References | Design |
| --- | --- | --- |
| Silverado Trail, 0.08 km | Real 01–03 and 06. Games 02 and 04. | A broad paved shoulder follows the yellow centre lines between the first trellises. Long oak shadows cross the tarmac. |
| Mustard between trellises, 1.46 km | Real 04, 05, 09–11. Games 01–03. | Sunlit mustard and orange poppies edge weathered vineyard posts. Parallel vine rows run across the valley floor to the dry hills. |
| Stone winery terrace, 3.12 km | Real 06, 08, 09 and 14. Games 02 and 03. | A gravel turnoff climbs to the fieldstone cellar. Low walls, shaded tables, wine barrels and parasols line its tasting terrace. |
| Oak-shaded gate, 4.63 km | Real 02, 07, 13 and 15. Games 03 and 05. | A carved winery sign hangs between masonry piers. Iron gate leaves open under a spreading live oak. |
| Vaca and Mayacamas ranges, 6.18 km | Real 01, 03, 06, 10 and 12. Games 01 and 04. | A rise reveals both belts of tawny hills behind the vineyards. A convertible follows the bends and another rider pedals along the shoulder. |
| Mission winery, 7.84 km | Real 07, 08 and 15. Games 02 and 05. | A red-tiled arcade meets the white stucco bell tower. The road rises toward its bell opening and the courtyard beyond. |

Build the arcade, bell opening and stone terrace at rider scale. Vary the vineyard row direction and spacing across fields, retain clear driveway openings and use the distant hills to orient riders. Use repeatable geometry for vines, posts and gates. Share moving actors and release loaded images and meshes on exit. Compare the opening and busy winery approach with Caribana. Credits are in docs/worlds/napa/SOURCES.md.

The [six rider views and photo study](../../../worlds/napa/scenery/README.md) show how these details fit together. Keep both road lanes 3.6 m wide and place the bike midway along the paved shoulder on the right. Keep the chase eye on that side of the double yellow when the rider approaches an entrance. Ease the turn as a function of rider distance, aiming along a moving sightline so the camera never points back toward a gate.

Alternate the bare rows of mustard season with leafy hillsides. Use the owl box to set the hawk's scale. Across the valley the rocky crest should still be visible beside the balloon. Keep a clear opening behind the bell, and pivot it at the support beam. The hawk, wind wheel, balloon and bell all read the same ride clock as the moving car, flowers and cyclist.

## North Shore, Oahu (#2175)

Rider feedback in #912 asks to preserve the existing look and feel. Compare six matching positions before and after building the course. Retain the 14-degree bends over 180 metres, gentle rolling grades and original class stages along Kamehameha Highway.

| Rider view | References | Design |
| --- | --- | --- |
| Haleiwa town, 0.08 km | Real 02, 04, 05 and 12. Games 02 and 03. | A surfer sign points to timber shops with raised false fronts. A fruit scale sways under the awning opposite a pickup with boards on its rack. |
| Anahulu River, 1.33 km | Real 02, 06 and 10. Games 03 and 04. | Two concrete arches carry Rainbow Bridge over the turquoise river. A paddleboarder crosses the inlet beside the first span. |
| Waimea Bay, 2.86 km | Real 01, 08, 10, 11 and 14. Games 01 and 02. | The highway rounds the rim of Waimea Bay. A line of white water advances past Jump Rock toward the sand below the church tower. |
| Banzai Pipeline, 4.49 km | Real 08, 09, 11 and 13. Games 01 and 04. | A surfer carries a board toward the beach below the lookout. Another rides inside the curling lip of a turquoise wave throwing spray across the reef. |
| Sunset Beach, 6.56 km | Real 03, 06, 14 and 15. Games 02, 04 and 05. | A low road bridge and a separate path cross Paumalu Stream. A bent coconut palm catches the breeze above the golden beach opposite the bakery. |
| Kahuku shrimp trucks, 8.49 km | Real 02, 03, 07 and 12. Games 03 and 05. | Customers queue at a signed white shrimp truck and gather around picnic tables in the pullout. The turbines of the inland wind farm turn above the ponds. |

Use the two 80-foot spans in the state survey for Anahulu. At Sunset Beach, take the low road deck and path crossing from the Paumalu record linked in the sources. Keep the double yellow line and sand shoulders continuous through each approach. Pan across the bay and into the truck court slowly enough to keep the cyclist in view. Reduced motion holds the camera on the road.

Keep the crest of Waimea’s swell below the highway and give Pipeline a curling lip that moves sideways along the breaker. Build the food truck serving opening, palms, picnic tables and shoreline rock at rider scale. Compare the opening street and queue with Caribana. Share roadside materials and release all animated geometry on exit. Reference credits are in docs/worlds/northshore/SOURCES.md.

## Notting Hill Carnival (#2176)

For #2664 keep the three horizontal UV cells in LondonMas and the four in CarnivalPavements. Pad the feathered backpieces and flag-waving crowd with transparent pixels. Retain three distinct groups of London onlookers between flags. Keep the dancers, steel pan float and smoke on the ride clock, with their positions fixed under reduced motion.

Place the London streetscape around the original ten-degree bends over 150 metres. The avenue’s street trees, stucco bays, railings and concrete flyover establish London before the carnival artists and floats enter view. Preserve the complete GCN Quick HIIT Workout.

| Rider view | References | Design |
| --- | --- | --- |
| Ladbroke Grove, 0.08 km | Real 01, 04, 13 and 15. Games 01, 03 and 04. | A Jamaican flag catches the breeze above the corner shop. Spectators watch from iron balconies behind the stewards lining the kerb. |
| Feathered mas band, 1.04 km | Real 02, 05–09. Games 02 and 04. | A masquerader in a gold and turquoise shoulder fan steps beside the rider. The tall plumes trail the turn of the shoulders. |
| Corner sound system, 2.13 km | Real 01–04, 09 and 10. Games 02 and 05. | A selector raises an arm between banks of green and gold speaker cabinets. The open horns face the crowd on the corner. |
| Steel pan float, 3.09 km | Real 03, 09–11. Games 02 and 03. | A balloon garland arches over the pan players. Short sticks strike the bright tenor pans beside the tall bass drums. |
| Westway flyover, 4.37 km | Real 01, 04, 13 and 15. Games 01 and 05. | Confetti falls through a patch of sun at the Westway. Painted market bays and bright festoons fill the gaps between the concrete piers. |
| Jerk grills and food stalls, 5.61 km | Real 04, 10–12 and 14. Games 01 and 03. | The cook turns food above a split drum grill. Thin smoke drifts past a striped awning toward a stall selling fruit drinks. |

Model the open speaker mouths, band headdresses, steel pan bowls and the underside of the flyover. Reuse crowd geometry and animate the nearest performers, float and grill smoke from elapsed race time. Release scene-owned assets on exit. Compare the opening and pan float with Caribana. The reference credits are in docs/worlds/nottinghill/SOURCES.md.

Build a projecting shopfront, sash bays, porch steps, balcony spectators and a white Grove street plate. Support the flag along its hoist and let its outer edge move on the ride clock. Give the foreground mas dancer a separate three-dimensional figure with a crown and a fan carried on the shoulders. Swing the arms against the stepping legs. The feather tips follow the shoulder movement with a slight delay. Keep the distant band’s three costume cells, the four crowd cells and the same atlas budget. Blend the look ahead through each landmark so the rider stays in frame through the approach and departure. Use the forward view and the same elapsed time of zero for secondary motion when reduced motion is selected.

Turn the sound system toward the approach. Raise the selector between open scoop boxes, circular drivers and smaller flared horns. Animate the cueing arm from the shoulder. The pan lorry carries the band on a separate open deck. Place the shallow lead pans in stands and the deeper bass pans by the rails. Keep the sticks attached to the wrists and stagger the strokes. Leave space between the musicians and the garland for a view through to the far side of the street.

Keep the Westway’s concrete road deck distinct from the nearby railway. Flare the supports under the beams and set painted market bays back in shadow. Let small pieces of confetti turn through sunlight before the entrance. Open the steel drum along its length so the charred grate and portions remain visible. Animate the cook’s tongs above the grate. Lift the smoke from the food and let it spread as it drifts toward the stalls. Keep both the market and the stalls outside the riding line.

## Avenida 9 de Julio (#2177)

Use the [street and building photographs](../../../worlds/nuevedejulio/README.md#riding-north-on-avenida-9-de-julio) to model the theatre on the west side and the Ministry with two lower wings. Put the bus lanes either side of an eight-metre platform, reversing the normal direction so passengers can board from the right. Separate both paths from the monument. Drive the wheels, taxis, buses, motorcycle, countdown and crossing from ride time. Hold the secondary motion on pause and in reduced motion. Preserve the class and route samples.

The 18 km class course adapts the avenue to its 24 stages, with the original two-degree bends over 600 metres. Model the avenue in metres so a line of cars, the bus platform and the 67.5-metre obelisk give three distinct measures of scale.

| Rider view | References | Design |
| --- | --- | --- |
| Avenida 9 de Julio, 0.08 km | Real 01, 03, 05 and 14. Games 01 and 05. | A yellow-roofed black taxi and a helmeted motorcyclist pass violet jacarandas. The seven lanes sit between planted islands, parallel side streets and the central bus corridor. Violet petals collect at the kerb. |
| Metrobus station, 3.21 km | Real 02, 04, 08–11 and 15. Games 03 and 05. | The green 59 and red 67 pass on opposite sides of a shared island. Both keep their right-hand doors beside the platform. Forked steel supports hold a yellow canopy above green glass, route numbers and a tactile strip. |
| Ministry of Health, 6.74 km | Real 04, 12 and 14. Games 01 and 02. | The pale Ministry rises above its two lower wings. Look for the tall bronze entrance, a grid of sash windows, the steel profile on the end wall and the red and white mast. |
| Teatro Colón, 9.78 km | Real 03, 06 and 13. Games 01 and 02. | On the left across Cerrito, three arched openings rise above a ribbed blue canopy. Rows of pediments, small round windows, a balcony and a high gable pick out Teatro Colón beyond the jacarandas. |
| Multi-stage crossing, 13.62 km | Real 02, 04, 06, 08–10. Games 03–05. | White stripes stop at each planted island. A motorbike waiting box sits ahead of the stop line. A pedestrian walks beside the tactile paving below a countdown signal. Green newspaper stalls and a Subte entrance mark the pavement. |
| Plaza de la República, 17.53 km | Real 01, 03, 05–07, 11 and 15. Games 01, 02 and 04. | The Obelisco stands inside a metal fence between two planted gardens. Four small windows sit below the pointed tip. Warm uplights, the green BA letters and lit corner signs frame the approach. Through traffic passes clear of the plaza. |

Use a four-sided tapered shaft and distinct cap, the opera house’s architectural bays and the Ministry’s steel portrait. The crossing markings and traffic lanes must meet across each island. Give the colectivo, taxis and waiting or walking pedestrians bounded movement on race time. Share roadside materials and release loaded artwork on exit. Compare the opening and dusk plaza with Caribana. Credits are in docs/worlds/nuevedejulio/SOURCES.md.

## Okinawa Coast Road (#2178)

The island course retains the original twenty-degree bends over 120 metres outside the long Kouri Bridge crossing. Give the narrow road low seawalls so the rider can see the shift from white sand through clear lagoon to dark offshore reef.

| Rider view | References | Design |
| --- | --- | --- |
| Route 58, 0.08 km | Real 01, 05, 06 and 15. Games 01 and 03. | The Hentona bus approaches on the far side of the orange line. A tiled shelter and yellow bus stop stand beside the sea. The rider keeps left. |
| Shisa village, 2.76 km | Real 01, 05 and 06. Games 01–03. | The shop banner moves beside turquoise awnings and a bank of drinks. Shisa watch the coral gate and the screened courtyard under a red-tiled roof. |
| Kouri Bridge, 5.47 km | Real 02–04, 07 and 14. Games 01 and 04. | The bridge crosses pale reef patches. A blue-canopied boat passes the raised footway. The road leads toward Kouri Island and its observation tower. |
| Mushroom islets, 8.91 km | Real 09, 12 and 13. Games 02 and 05. | Two undercut limestone stacks rise from the same shallow reef. One splits into uneven peaks. The other spreads into a broad ledge above a dark, narrow stem. |
| Coral beach, 11.83 km | Real 08, 11–13 and 15. Games 03–05. | Blue parasols line the pale crescent. A lifeguard stand overlooks a swimmer inside the floats and a pedal trike farther out. Stepped white terraces wrap the point. |
| Cape Manzamo, 16.19 km | Real 05, 09, 10 and 15. Games 02 and 05. | A grass path runs to the elephant-trunk cliff. Foam breaks beneath the arch. A white sightseeing boat follows the edge of the darker reef. |

Build the bridge deck, parapet, pier caps and regularly spaced supports in metres. The two eroded limestone landmarks need distinct silhouettes. Keep the opening in Cape Manzamo’s trunk visible to the riding camera. Give the village greenery, swimming figures and cresting foam bounded movement on race time. Compare the village and bridge with Caribana. Credits are in docs/worlds/okinawa/SOURCES.md.

### Left-hand traffic and shoreline views

Use the [photo study](../../../worlds/okinawa/scenery/README.md) for the six views. This ride connects parts of northern Okinawa in 16.88 km and brings beach trails and the cliff close to the road. Preserve the existing route, climb, cadence and resistance. Place the rider in the left lane and bring the chase and shadow to the same lane. The asphalt is 30 mm above the route. Keep the blue-striped Hentona bus to the rider's right in its own lane.

Bake the Route 58 walls and stop, vending machines, red tiles, limestone gate, privacy screen and shop into the verge. On the 1,960 m bridge, keep the raised walkway on the left, beyond the white line. Use 24 piers, a 60 m span at each end and 80 m between piers. Give the two stacks on Thinu Beach different profiles. Set the hotel on a point beyond the swimmers at Manza Beach. Join the elephant's trunk to a headland and show the arch against deep water.

Keep small moving models local to their part of the course. Use the ride clock for travel, cloth and wheels. Reuse geometry, share materials and drop each model's pose when out of range. Route reduced motion through the existing fixed clock and straight chase. Ease into and out of each turn around the bike, following a point ahead as the rider passes. Keep the screen clear for cadence and standings. Refresh both preview crops from a Low ride.

## Oktoberfest, Munich (#2179)

The course follows the original eight-degree bends over 150 metres. Keep enough clear road between the tents for the rider to overtake the procession. The reference folder includes all 15 photographs, five game views and their credits, restored in a3b75bcdf.

| Rider view | References | Design |
| --- | --- | --- |
| Wiesn main street, 0.08 km | Real 01–03 and 08–09. Games 01 and 03. | A garlanded gateway spans the crowded Wiesn. A tilted golden stein turns above the timber balconies, striped poles and painted gables. |
| Brass procession, 1.86 km | Real 04–07. Games 01 and 02. | A trombonist works the slide beside rows of brass players and a drum. Blue-and-white flags cross the avenue in front of Schottenhamel. |
| Brewery dray, 3.41 km | Real 04 and 07. Games 02 and 03. | Six black draught horses walk in pairs past the beer tents. Blue rosettes, reins, flowers and two tiers of round oak casks travel with the wagon. |
| Bavaria and Ruhmeshalle, 5.79 km | Real 02, 11 and 14. Games 04 and 05. | Bavaria holds an oak wreath above a seated lion. Balloons rise past musicians on the steps between the two wings of the Ruhmeshalle. |
| Gingerbread market, 7.71 km | Real 01, 03, 08 and 09. Games 01 and 03. | Red gingham, iced hearts and salted pretzels hang above the stalls. Light glints off a turning almond roaster as dusk falls. |
| Fairground at night, 10.19 km | Real 02, 10–13 and 15. Games 03 and 05. | Forty upright gondolas circle the lit wheel. Horses turn on a two-storey carousel beside five staggered coaster loops. |

Treat the two parade scenes and the second Sunday concert as separate moments on a compressed course. Keep the middle of the street open for passing riders. Set each horse's feet down in a four-beat walk and roll the wheels at the same road speed. Keep the cabins upright as their suspension points turn. Group repeated geometry by moving part, share paints and place the streetside details in the Blender course's distance chunks. Release the textures and moving parts on exit. Keep the six views aligned with the [reference notes](../../../worlds/oktoberfest/SOURCES.md#riding-the-wiesn).

## Old Town Criterium (#2180)

Retain the existing elevation samples, stage distances, advertised climb and starter unlock. Redistribute the heading through the townhouse corner over a 20 m arc, with a straight entry and exit. Open the frontage beside the seventh sprint so the west portal is visible across the square. Model the visible faces of the spire, portal and gables in silhouette, match the size of the setts to the bicycle tyres and keep the street furniture outside the riding line. The bannered rails and the three crowd rows overlap at different depths. Keep objects anchored to the local grade.

| Rider view | References | Design |
| --- | --- | --- |
| Steenstraat, 0.08 km | Real 06–09, 11 and 15. Games 01 and 03. | Shuttered townhouses crowd the narrow street. The changing sun picks out the rounded blue-grey setts and their dark joints. |
| Cathedral kick, 2.53 km | Real 01–05 and 13. Games 01–03. | Bannered steel crowd barriers narrow the uphill sprint. Fans three deep cheer beneath the west tower on the skyline. |
| Townhouse turn, 4.31 km | Real 06–09, 11 and 12. Games 01 and 04. | Bollards draw a line around the kerb of the right-angle corner. Closely spaced shutters, gables and overhead pennants turn with the bunch. |
| Café terraces, 6.98 km | Real 01, 02, 10, 12 and 13. Games 02 and 04. | Striped parasols shade café tables, chairs and shopfronts behind the barriers. Warm plaster faces the hard midday shadows. |
| Cathedral square, 10.45 km | Real 01–05, 13 and 14. Games 01 and 05. | Buttresses, pointed windows and a layered west portal resolve below the distant spire as the rider climbs into the square. |
| Finish straight, 14.05 km | Real 01, 03, 05 and 13. Games 02 and 05. | The truss gantry spans the setts beside the lap board. The bell and waving flags stand against sunlight on the cathedral stone. |

Bake the cathedral stone, window tracery, contact shadows and shop fronts. Share the spectator atlas and street furniture. Give each bounded group of moving supporters a deterministic phase. Use the existing race clock for the bell and pennants. Compare both tablet captures against the submitted-frame and draw-call evidence for Caribana. Original references and licences are in docs/worlds/oldtown/SOURCES.md.

## Oregon Coast (#2181)

Condense the north-to-south Highway 101 landmarks into the historical FTP Builder stages. Keep the ocean on the west side and spruce on the inland slope. Shape the two lighthouse sites separately. Render the tidal channel under the steel bridge and the opening in the Boardman arch from the rider’s side of the guardrail.

| Rider view | References | Design |
| --- | --- | --- |
| Highway 101, 0.08 km | Real 01–05 and 13. Games 01 and 03. | A bright fish windsock lifts over a shingled coastal shop. A green cycle marker, baskets of flowers and wet timber-backed guardrails frame the bend through the spruce. |
| Cannon Beach, 3.18 km | Real 06, 07, 13 and 14. Games 01 and 05. | A tufted puffin returns with a fish across Haystack Rock and the Needles. The retreating tide leaves pools and broken reflections among driftwood and sea stars. |
| Yaquina Head, 6.83 km | Real 05 and 11. Games 01 and 04. See the BLM photographs in Sources. | A white tower with a black lantern and double flash rises from a fenced basalt shelf. A harbour seal lifts its head beside a pup on dark cobbles below the trail. |
| Yaquina Bay Bridge, 9.96 km | Real 03, 10 and 11. Games 02 and 04. | The green ribs of the main arch rise from below the deck. Deco pylons, riveted braces and narrow hangers frame a crab boat leaving Newport. |
| Heceta Head, 14.34 km | Real 08, 09 and 12. Games 03 and 04. | A red-capped lighthouse stands above a steep spruce point. Two oil houses and a white keeper’s duplex follow the path. A grey whale surfaces offshore. |
| Boardman headlands, 18.86 km | Real 02, 05 and 12–14. Games 01, 03 and 05. | Two natural bridges frame a sheltered blue-green cove. Spruce lean into the wind above them and white spray lifts from a cleft in the rock. |

Use merged native meshes for the rock, truss, roadway and keeper buildings. Vary the silhouette and spacing of spruce clumps. Place beach logs, pale breakers and distant headlands at different depths. Sample wind, beacon and breaker movement from the ride clock. Compare the submitted frames on the forest and lighthouse stretches to Caribana. Credits are in docs/worlds/oregon/SOURCES.md.

### The north coast

Model one change in the weather along a continuous southbound route. Keep a pearly band above the horizon and push the dark spruce closer together on the inland side. The damp highway has a double yellow centreline, broad shoulders, steel rails with timber blocks, green bike markers and brown turnoff signs. Light from one side picks out roof ridges, porch posts, gable trim and planters against shingle siding. The bicycle on the route sign and the bright fish over the shop should read before the text on the signs. Hinge the windsock at the mouth and let the wave travel into the fins.

At Cannon Beach show a broad blunt stack with fissures, grassy ledges and dark wet feet, then two separate spires to the south. Break the waterline into foam, shallow pools and wet sand. Scatter logs on the grey upper strand. A puffin carries a silvery fish above the driftwood. Use dark underwings, gold head plumes, white cheeks and a strong orange bill. Rotate each wing at its shoulder and bend the tips with a short delay. Keep the flight loop clear of the road. Shift the view gradually with distance so the rider remains in view on the way in and out. Reduced motion keeps the forward camera, and a paused clock stops every moving part.

### The two Yaquinas

Yaquina Head is a white brick tower with a black first-order lantern. Use a projecting gallery on radial brackets, a white gabled annex with a chimney, a picket fence and a narrow path across the grassy terrace. Show two soft pulses of light lasting two seconds each, with dark periods of two and fourteen seconds. Down on the algae-covered shelf, a spotted harbour seal lifts its whiskered head beside a pup. Keep the cove below the path and visible from the road.

Yaquina Bay is the crossing in Newport. Bring the green arch out of the water on paired footings and through the deck on either side of the rider. Taper the ribs toward the middle and connect them with overhead braces well above the rider. Separate the subsidiary spans from the main arch with stepped concrete towers. The bridge is compressed to the length of the existing channel. Frame a working boat with a wheelhouse, floats, trap stacks and wake against breakwater stones, marina pilings and bright cannery fronts. Keep the water visible between the pier shafts.

### The southern headlands

Heceta has a much shorter white light with a vermilion cap. The glass lantern turns once every ten seconds. Beyond it on the clifftop path are two oil houses. The mirrored keeper’s duplex and porch sit lower in the spruce. Leave a dark pocket between ridges for the water to turn pale around outcrops below. A grey whale rolls into view and blows a fine split plume as it passes the point. Use a mottled back and a low line of knuckles behind the hump.

At Boardman use two unequal open spans over water. Vary the abutments, tilt the strata and blend hillside above with low vegetation and wind-shaped conifers. The foreground needs a dark rock shelf, pale foam and a brief spout through a cleft as each breaker arrives. Place a second ledge farther offshore so the eye reads the depth of the opening. Leave visible water between the spray and the bridge roof.

## Outback Highway (#2182)

Use the [Lasseter Highway references](../../../worlds/outback/README.md#from-erldunda-to-the-sunset-viewpoint) for the two station yards, animal signs, wheel groups, red dunes, vegetation and rock profiles. Animate the emu, wheel rotation, trailer motion, dust, fan and eagle from the ride clock. Hold secondary motion when paused or reduced. Preserve the class, centreline, elevation and left lane. Keep every moving vehicle clear of the rider.

Condense the Lasseter Highway into the historical Running on Empty stages. Use the driving side of the Australian highway for the rider and keep the road train in the opposite lane. Use separate silhouettes and distances for the long flat table of Mount Conner, rounded Kata Tjuta domes and the grooved west face of Uluru.

| Rider view | References | Design |
| --- | --- | --- |
| Erldunda turnoff, 0.08 km | Real 01, 06–08 and 15. Games 02 and 03. | A yellow and red canopy shelters the Erldunda fuel pumps. A sculpted kangaroo tops the timber sign. An emu looks up inside the fence. A brown B4 distance board and red wheel ruts lead towards the open highway. |
| Road train, 1.71 km | Real 01, 05 and 15. Games 02, 03 and 05. | A long bonnet, chrome grille guard and amber warning plates announce a road train approaching in the opposite lane. Wheels turn beneath three articulated stock trailers. Dust rolls off the outer tyres and a brief gust reaches the rider. |
| Curtin Springs, 3.62 km | Real 07, 08, 11 and 14. Games 02 and 03. | An open metal arch spans the Curtin Springs entrance. Low stone walls, painted tyre planters, blue fingerposts and twin red phone hoods distinguish the forecourt from Erldunda. A ceiling fan turns under the Bough Shed roof. |
| Mount Conner lookout, 5.41 km | Real 06, 10, 13 and 14. Games 02 and 05. | Mount Conner has a long flat top, a steep band of orange cliff and a fluted apron. The turnout has a shelter and water tank. A wedge-tailed eagle banks over the shoulder with its outer feathers spread. A pale salt pan lies across the road. |
| Kata Tjuta, 7.88 km | Real 03, 04, 09 and 15. Games 02–04. | Low dunes and groves of slender desert oaks frame the distant Kata Tjuta skyline. The cluster has two high points separated by smaller rounded domes and deep notches. Late light turns the group violet. |
| Uluru at dusk, 10.21 km | Real 02, 09 and 12. Games 01, 03 and 04. | A brown direction board and a low post and wire fence mark the final approach. Warm light picks out Uluru’s fluted west face. Dark scrub and seed heads frame the ridged silhouette beneath a pink and violet sky. |

Grade the red verge down from the seal and stretch the wheel ruts along the road. Build the three trailers, couplings and wheels at their own physical lengths. Dust and eagle flight follow the ride clock. Use a bounded set of native scrub clusters and warm the rock faces as the sky cools near the finish. Compare the busiest passing sequence with the Caribana tablet evidence. Credits are in docs/worlds/outback/SOURCES.md.

## Overseas Highway (#2183)

Fit the Florida Keys crossing to the original Time to Spin Out stages. Keep both bridge decks above open water with the old railway on the Gulf side. Deck joints, piers and the Pigeon Key ramp follow the same physical alignment. The single navigation hump rises above an otherwise low time-trial course.

| Rider view | References | Design |
| --- | --- | --- |
| Marathon, 0.08 km | Real 01, 02 and 15. Games 02–03. | A leaning palm frames the green bridge sign where the striped shoulder and silver rails meet the pale concrete parapet. |
| Old Seven Mile Bridge, 1.51 km | Real 03, 08, 10 and 11. Games 01 and 04. | The blue and yellow Pigeon Key Express carries two open carriages above blue steel girders and tapered piers on the rider’s right. |
| Pigeon Key, 2.87 km | Real 05–07, 09 and 13. Games 02–04. | A steep timber ramp reaches the white porches and yellow cottages. A flag flutters above the saltwater pool. |
| Moser Channel, 4.42 km | Real 01–06 and 08. Games 01 and 04. | From the crest, a white wake leads to a fishing launch passing through a break in the old railway. |
| Fred the Tree, 6.31 km | Real 04, 08, 10–12 and 14. Games 01, 04 and 05. | A pelican skims the water below a windblown pine and a smaller companion on the old concrete arches. |
| Little Duck Key, 8.02 km | Real 02, 05, 09, 13–15. Games 02, 03 and 05. | The palms and thatched picnic shelters at Veterans Memorial Beach mark the return to land. A sunshade ripples in the sea breeze. |

See [the six camera studies and new photographs](../../../worlds/overseas/scenery/README.md). Give the steel spans and the later concrete arches different lengths. Leave water visible through three gaps in the old line. Place the fishing cart and moving rod on the narrower western pier at 7.16 km. Fit the island around the old piers. Keep the tram wheels on the trail, flags on their masts and the pines above adjacent arch supports.

Use moving targets ahead of the bicycle to ease the camera through each turn. The rider and both tyres stay in front of the camera and clear of the tablet panels. Take animation time from the race clock and omit distant moving groups. Keep the map previews, pier geometry, colour maps and moving parts local for an offline finish. Compare opening and Pigeon Key tablet frame submissions with Caribana. The [original credits](../../../worlds/overseas/SOURCES.md) cover the first reference set.

## Torres del Paine (#2184)

Map Select and Race Setup load the original GCN class and its local authored course. Centreline elevations drive the rider and HUD. The Cuernos have a dark sedimentary cap above pale granite, while the slender Torres form a separate skyline farther along the course. Both occupy fixed coordinates. Bake shade into the rocky shore and use the lightest sky values for the snowfields.

| Rider view | References | Design |
| --- | --- | --- |
| Pehoé gravel, 0.08 km | Real 01–02 and 11. Games 02 and 04. | Pale gravel tracks cut through straw coirón and low cushions of yellow mata barrosa. Wind bows the grass below a slatted timber welcome sign. Lenticular clouds hang above the ridges. |
| Cuernos shore, 2.24 km | Real 03–05, 10 and 14. Games 01 and 03. | A condor banks over turquoise water. Morning light catches pale granite between dark shale caps and a darker base. Snow gullies descend from Paine Grande on the left. |
| Guanaco grazing ground, 4.57 km | Real 06, 09 and 12. Games 01–02. | A guanaco lowers its grey muzzle into the grass. A pale chulengo and an alert adult with pointed ears stand beside it, their cream bellies bright against the scrub. |
| Salto Grande, 7.22 km | Real 07–08 and 15. Games 03–04. | The river breaks across dark stepped rock into a basin of blue foam. Bursts of spray cross the falls beyond the wooden rails of the mirador. |
| Torres overlook, 9.82 km | Real 04, 11 and 13–14. Games 03 and 05. | The three warm granite blades of the Torres rise from a jade tarn and broken moraine. Wind lifts a veil of snow off the ridge. |
| Lake Pehoé return, 12.54 km | Real 03, 05, 07, 10 and 15. Games 04–05. | A narrow trestle bridge leads to the red Pehoé lodge and its long window wall. A two-hulled passenger boat trails a white wake in the open water. |

Merge the gravel, wheel ruts and tussocks into local sections. Keep both lake levels tied to the waterfall lip and banks. Use the ride clock for the grass, the bank of the condor, the grazing neck, the spray, the snow plume and the boat. Tilt the wings into each turn. Keep the long views on an arc about the bike. Let the aim move on with the rider as each near subject passes. Keep the rear tyre above the route display. These viewpoints combine separate landscapes and walking routes into the workout. Dispose of shared geometry, textures and water materials on exit. Use the Caribana submitted-frame measurement in the opening and at Salto Grande. See ADRs 0021, 0023, 0030, 0034 and 0035, the performance-budget design and docs/worlds/paine/SOURCES.md.

## The Palouse (#2185)

Map Select and Race Setup load the historical class into the authored-course renderer. The sampled centreline supplies the elevation for the road, rider and HUD. Carry the crops across every fold of the terrain. The butte stays fixed and rises above the lower fields as the elevation and viewing angle change. All 15 real photos, five game views and accompanying credits are present in docs/worlds/palouse.

| Rider view | References | Design |
| --- | --- | --- |
| Wheat-hill road, 0.08 km | Real 01, 03, 07 and 13. Games 02 and 04. | Wheat heads bend above the gravel verge near a blue Palouse sign. A meadowlark perches by the wheel fence. Gold and green fields sweep into long violet shadows beyond the crest. |
| Red barn hollow, 2.76 km | Real 02, 05, 10 and 13. Games 01 and 04. | A red barn with a curved roof and white cross doors faces the gravel drive. A silver wind pump turns beside the stock tank. Across the yard, a grain truck waits by the silo and a poplar windbreak. |
| Harvest turn, 5.48 km | Real 03, 09 and 12. Games 01–03. | A green hillside combine cuts along the gravel bend. Its reel feeds standing wheat toward the cab. Chaff rises behind the machine. A second machine unloads near the truck beyond. |
| Colfax grain siding, 8.25 km | Real 02, 07, 12 and 13. Games 03 and 04. | A yellow locomotive shunts covered grain cars in front of white elevators. Loading chutes reach down beside the rails. Brick shops with striped awnings and a timber depot flank the siding. |
| Steptoe Butte, 12.32 km | Real 01, 06 and 15. Games 02 and 05. | A paraglider banks past a rounded quartzite summit. A single winding road climbs its flank to the radio masts. The foreground apple trees belong to an old orchard. |
| Golden-hour overlook, 17.62 km | Real 04, 06, 11 and 14. Games 01 and 05. | A hawk glides above the timber lookout rail. A scattering of farm roofs, trees and converging harvest tracks gives scale to successive ridges falling into the evening haze. |

Give farmstead and railroad buildings separate silhouettes. Alternate crop colours across broad plots and run the finer harvest lines along their contours. Bake relief and long field shadows into vertex colours. Use the ride clock for near-field wheat, the reel and grain hoppers. Bound the active actors by distance and release their shared geometry and textures on exit. Compare submitted frames at the opening and grain siding with Caribana. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035, and docs/worlds/palouse/SOURCES.md.

### Wheat and wind

At the first crest, leave the middle of the view open between a small blue roadside sign and a fence of iron wheels. The nearby post carries a yellow-breasted meadowlark with a dark chevron. Its singing motion is visible in the lifted head and bill. Keep crop roots in the soil as a gust travels along the verge. The hills have separate bands of cut straw and standing grain. Warm light picks out the shoulders of each fold and cooler shade follows the troughs.

Frame the drive from the road with the barn gable on one side and the pump tower on the other. Show the curved roofline, sliding doors, twin vents and the ribs on the adjacent silo in relief. The pump turns as one assembly on the tower head. A crank drives the vertical rod toward the water tank. Both the bird and pump follow the ride clock, including pause, resume and reduced motion. Keep the chase view close enough to see them and ease the turn back toward the road before passing them.

### The harvest and the siding

Separate the working header from the rear dust. Model the drum, spokes and tines around a common axle in front of the cab. Keep a clear strip of stubble behind the machine. Warm flecks and a low plume travel back from the chaffer before fading. The second machine extends its auger over a stationary bed.

At Colfax, the bins, headhouse and gallery have different heights. A dark rail bed leads the eye along the siding to the depot, past the bright engine and the sloped hoppers. All wheels and couplers share the rail datum and the same change of distance. Keep the train on its spur during the whole shunting movement. The locomotive is an interpretation of local grain traffic.

### The two horizons

The summit and the overlook answer different questions. At Steptoe, show how tall the butte stands against the fields. Trace its access road, summit masts and rock ribs in relief. A ribbed, curved canopy carries a seated pilot over the field below. Keep the suspension lines joined throughout the turn.

At the last lookout, open a broad view down into the loess folds. Fields and small farm groups follow the slopes in front of successive softer ridges. The road and timber rail run across the foreground. A Swainson’s hawk turns on broad wings with dark trailing edges and a slightly raised tip. A gradual change of camera bearing keeps the rider in frame. Use a fixed forward chase view with reduced motion.

## San Fermín, Pamplona (#2186)

Use the [photographic references](../../../worlds/pamplona/README.md#from-santo-domingo-to-the-toril) for the niche, clock and bell silhouette, market, wet stone bands, windows, tunnel and galleries. Use the same ride clock for each runner’s stride, arm swing, newspaper, flags, waving spectators, scarf and confetti. Keep the existing centreline and workout. Preserve the standard chase camera under reduced motion.

Map Select and Race Setup bind the original class to the local authored-course renderer. Extend the real encierro sequence to the workout distance. Rebuild Mercaderes as an actual right-angle turn, widen Plaza Consistorial and align the final tunnel with the road. Keep the crowds behind the double barriers and the racing lane open.

| Rider view | References | Design |
| --- | --- | --- |
| Santo Domingo approach, 0.08 km | Real 01, 07–08 and 10. Games 01 and 02. | Three weathered rails lead uphill past the stone niche of San Fermín on the right. Runners hold rolled newspapers under a row of raised scarves. A medic and police officer stand between two numbered fences. The market ahead has arched iron fans and a red inscription. |
| Plaza Consistorial, 1.54 km | Real 05–06 and 09–10. Games 04 and 05. | In Plaza Consistorial the clock shows eight beneath three bells. A trumpeter stands between the two crests. Tall flags wave above the iron balconies and paired columns flank the central arch. The red and white crowd leaves the road clear. |
| Mercaderes turn, 3.16 km | Real 03–04, 07 and 15. Games 02–03. | The ochre Mercaderes corner forces a right turn into Estafeta. White enamel street plates, a red direction sign and a timber wall with a small camera opening mark the outside. People watch from rows of iron balconies above the bend. |
| Calle Estafeta, 5.02 km | Real 02–04, 08 and 09. Games 01 and 03. | Pairs of pale stone bands cross the dark, damp paving. A hanging scarf stirs over the runners. Sashes, balconies full of spectators, glazed galleries and shop shutters line the long street, with warm morning light on the upper storeys. |
| Telefónica barriers, 7.17 km | Real 01, 07–08 and 12. Games 01 and 04. | The street widens beside the Telefónica building. Its grid of tall windows overlooks the turn towards the plane trees. Spectators lean over the outer fence as red and white confetti tumbles past staff in the passage between rails. |
| Callejón entrance, 8.92 km | Real 10–11 and 14. Games 02 and 05. | The Callejón narrows under a low white ceiling. Red wooden gates frame the patch of sand ahead. Three tiers of spectators, crimson drapes with gold borders, a covered gallery and the opposite toril enclose the ring. |

Model the urban canyon, cross-street openings, balconies, town hall and the bullring portal in three dimensions. Bake the contrast between blue street shade and sunlit cornices into the building materials. Render the repeated crowds and timber sections in bounded sections. Update runner, hanging scarf and light confetti from ride time, and dispose of their textures, geometries and materials with the route. Compare the opening and packed street with Caribana. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035, and docs/worlds/pamplona/SOURCES.md.

## Ffordd Pen Llech (#2187)

Keep the famous street short within the longer historical class. Approach across Morfa Harlech and the town, put the measured steep metres and tight hairpin inside the sustained work stage, then finish above the bay. Share the centreline between rider pitch, road, grade and HUD. Keep houses vertical and step their foundations so their sills make the slope legible.

| Rider view | References | Design |
| --- | --- | --- |
| Morfa Harlech approach, 0.08 km | Real 11–15. Games 01 and 04. | A yellow cab approaches on the Cambrian Coast line beyond the pasture. Marram grass breaks up the sand above Tremadog Bay. |
| Stryd Fawr terraces, 3.42 km | Real 04–10. Games 02 and 05. | A teapot sign swings above a red post box on Stryd Fawr. Flowers spill from the baskets of a parked bicycle. |
| Ffordd Pen Llech foot, 10.86 km | Real 01–03 and 05–06. Games 02–03. | A marshal stands by the no-entry sign at the bottom of the closed race course. The wet lane narrows between stone walls. |
| The steepest metres, 11.12 km | Real 01–04. Games 02–03 and 05. | Red, white and green pennants hang by a cottage above the ivy. Spectators line the steep slope beside chalk marks. |
| Upper left hairpin, 11.20 km | Real 01–04, 07 and 15. Games 02–03. | The road turns sharply left around a grassy bank. A lamp and a bank of lilac hydrangeas mark the turn. |
| Castle and bay overlook, 13.68 km | Real 11–15. Games 01, 04 and 05. | A tyre swing hangs below the footbridge. Beyond it the twin towers of the gatehouse rise above the outer wall. |

Use [the Harlech photo study and six race mocks](../../../worlds/penllech/scenery/README.md) for the view from the saddle. Follow the Cambrian Coast train across the opening, then switch from fences to shop windows and a swinging sign. Show a closed hill climb. Preserve the no-entry disc below the lane and put the spectators behind the road edge.

Ease into the left bend without aiming the camera across the inside verge. Break the enclosing walls at the grass bank. Follow the bridge to the castle entrance between two tall round towers. Keep the playground visible below the bridge.

On the steep bend, a single diagonal across the road can lift the asphalt above the wheel track. Split the surface at the centreline and use quarter-metre sections from 11,192 to 11,228 m. Keep the workout’s existing four-metre route samples. Check the shadow between them at 11,209.5 and 11,214 m.

Animate the train, sign, pennants, spectator, swing and flags on ride time. Keep their motion local and release the meshes and textures on exit. Compare the opening and the sustained climb with Caribana. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035 and [the original references](../../../worlds/penllech/SOURCES.md).

## Pike Place at Dawn (#2188)

Map Select and Race Setup load the historical workout into the local authored-course renderer. Extend the market street and waterfront approach to the workout distance. The clock, steel sign frame, low stall roofs, downhill sightline and ferries give the rider distinct near, middle and distant landmarks. Retain the actual market sign wording and model its steel supports.

| Rider view | References | Design |
| --- | --- | --- |
| Public Market Center clock, 0.08 km | Real 01, 04, 06–08 and 12. Games 01 and 03. | An open lattice carries three lines of red neon and a pale dial over the brick. A timber-sided green flatbed and scarlet umbrellas flank the crossing. |
| Fish counter, 1.79 km | Real 02, 09 and 13. Games 02 and 04. | A head-first salmon arcs over a sloping bed of ice between the fishmongers. Copper crabs, red-edged cards and a row of warm pendants stand out under the deep canopy. |
| Farmers Market arcade, 3.38 km | Real 01, 05, 07–08 and 15. Games 01 and 03. | Below Meet the Producer, a hanging scale rocks above pyramids of fruit. Pepper and garlic ropes and buckets of dahlias and sunflowers frame the green columns. |
| Post Alley entrance, 5.22 km | Real 03, 08 and 14. Games 02, 04 and 05. | Stepped arms hold a turquoise Post Alley crest above the brick opening. Steam drifts from the coffee window past outdoor chairs, arched windows and festoon lamps. |
| Elliott Bay descent, 7.69 km | Real 03, 10–12. Games 01 and 05. | A double-ended ferry crosses rippled water off the piled pier. The Great Wheel turns above its braced feet while all 42 cabins stay upright. Golden grass and purple alliums line the rail. |
| Downtown dawn, 10.13 km | Real 03, 05 and 10–12. Games 03–05. | The Space Needle’s gold double-deck lift climbs between the pinched supports. Smith Tower’s pale pyramid and Columbia’s stepped dark glass rise from the far wharves. |

Use brick courses and crosswalk paint aligned with the physical road. Open the Post Alley gap between brick buildings. Keep the Olympic ridgeline, skyline, pier, wheel axle and Space Needle fixed to the course. Carry the salmon from the pavement side to the far counter on a parabola. Rock the scale from its hanging point. Keep cabins level as their suspension points travel round the rim. The fish, scale, coffee steam, ferry, wheel and lift read the same ride clock, held for reduced motion and on pause. Ease back into the road heading before passing each target. The two catalogue views use the clock and skyline with the cyclist in frame. Merge repeated stalls and curb detail by section. Release textures, geometry and materials on exit. Compare the submitted frames at the clock and the produce arcade with Caribana. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035, and docs/worlds/pikeplace/SOURCES.md.

## Playground Park Loop (#2189)

Five circuits share the same park furniture and terrain. Distance and elapsed time continue across the painted lap line. The route curves round a central pond. Keep the play structures and the water visible through openings in the mature tree canopy.

| Rider view | References | Design |
| --- | --- | --- |
| Park gate, 0.08 km | Real 11, 12 and 15. Games 01 and 03. | A pair of striped flower wheels turn beside a wrought iron arch. Stone piers, lamps and gold lettering frame the path, with a bicycle parked beside the flowers. |
| Timber fort, 0.43 km | Real 02, 03, 07, 08 and 09. Games 01 and 02. | Turrets rise above a rope bridge and a pair of bright slides. A woven swing arcs beside the roundabout on the blue play surface. |
| Splash terrace, 0.89 km | Real 01, 03–06 and 13. Games 02 and 05. | A red water wheel spins beside three blue spray hoops. The yellow bucket tips above two children running through low jets, with the benches under green shade sails. |
| Family promenade, 1.32 km | Real 08–12 and 15. Games 01 and 03. | On a separate path a runner pushes a three-wheel stroller and a helmeted child kicks a scooter. Green benches and globe lamps line the walk. An ice cream tricycle stands under a striped parasol. |
| Fountain pond, 1.85 km | Real 04, 06 and 14. Games 04 and 05. | A mallard and her ducklings leave small wakes beneath a willow. Arcs of water fall from a stone fountain beside an open bandstand. |
| Picnic meadow, 2.30 km | Real 07, 10, 11 and 13. Games 02–04. | Families picnic on checkered blankets near a timber shelter. A red and yellow kite trails ribbons over the open lawn. Apartments rise above the far trees. |

Model the climbing frames, slides, swings, benches and shaded canopy at rider scale. Use fixed meshes for path paint and shadows, batch repeated furniture, and use the shared ride clock for the swing angle, spray and stroller wheels. Release each course resource on exit. Compare the gate and splash terrace with Caribana’s tablet capture. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035 and docs/worlds/playground/SOURCES.md.

**Gate and fort.** Put a pair of pinwheels with overlapping curved petals at one end of a flowerbed. Turn the two hubs in opposite directions. Keep the stone gate piers off the tarmac and leave the arch high enough for the full camera arc. On the approach to the fort, a ramp and a laced bridge lead up to timber towers above the play surface. Rotate the whole roundabout about its hub. Suspend the woven basket from two pivots on a braced beam. The ropes and rim travel together.

Keep the large trees in groups. Leave breaks in the canopy for the landmarks. A turn toward a landmark eases in on the approach and eases out before the rider has passed it. Use the same local station on every lap. Reduced motion keeps the forward view and holds the play equipment and pinwheels still.

**Water and walkers.** Use a patterned blue pad with a low, dry perimeter under two triangular shade sails. Leave room for the children to run in a loop between the spray hoops and the tipping bucket. A turn of the bucket sends a short stream over the lip. Let the last drops fall as the bucket rights itself. Place the red wheel above the hoops so its spokes stand out against the trees.

A separate walking path curves beside the straight. Move each family along a continuous oval on its side of the promenade. The stroller’s leading wheel and two large rear tyres track the turn. The runner holds the handle as their knees flex. The scooter has two front wheels and a low deck for the planted foot. Both hands follow the bar while the free foot pushes back and lifts.

**Fountain pond.** Open the sightline between the low bank and a column of spray. Water spills from a pair of stone bowls and lands in white rings. Place a bandstand behind the water and a willow over the shore. In the quieter water near the rider, a hen mallard leads five ducklings round a curve. Each turns at the same point with a slight delay. Keep the wakes behind the birds.

**Picnic meadow.** Face the end of the timber shelter toward the path to show its open trusses. Set bread and fruit beside seated people. Break up the tree line above the blankets with a distant group of apartment towers. The kite flyer holds the spool while a diamond sail swings on a line of constant length. Its tail follows the turn with a delay.

Use the gate for the first ride card and the meadow for the return. Keep the cyclist in view above the lower edge at the small map size. Take the six comparison views at the same distance, ride time, graphics tier and viewport as the earlier version.

## Prague Old Town (#2191)

Use the [Royal Way photo notes](../../../worlds/prague/README.md#from-the-powder-gate-to-hradčany) to place the landmarks. Let the camera turn into each view and return gradually. At the Orloj, turn six figures past each opening. On the bridge, leave views of the upstream weir and the downstream castle hill between statues. Keep the boat clear of the piers and the moving tram on a separate track below Nerudova. Stop secondary movement with the ride clock and in reduced motion.

The Royal Way follows an extended sequence of central Prague streets for the historical class. The tower gate opens into medieval streets and squares. Charles Bridge spans the Vltava before the climbing streets reach Hradčany.

| Rider view | References | Design |
| --- | --- | --- |
| Powder Tower gateway, 0.08 km | Real 02, 03 and 13. Games 01 and 02. | The ribbed arch of the Powder Gate frames the cobbled lane. A steep slate roof, carved niches and projecting gallery rise beside the Municipal House with its curved balcony, half-round mosaic and green glass dome. |
| Old Town Square, 3.64 km | Real 04–08, 13 and 14. Games 02 and 03. | The two spires of Týn Church rise behind stepped cream gables. Bubbles float above the square between the bronze Jan Hus group and a gilded figure on the Marian column. |
| Astronomical Clock, 6.12 km | Real 04, 06, 13 and 14. Games 01 and 03. | Gold circles, a blue dial and a separate painted calendar fill the Orloj. Two windows above the dial reveal passing figures on either side of an angel. Visitors gather below the clock. |
| Charles Bridge, 10.84 km | Real 01, 03, 09–11 and 15. Games 02 and 04. | Stone arches, thirty sculptures and warm lamps frame a view towards two unequal towers. The castle rises above the rooftops to the rider’s right. A dark glazed boat and swans pass below the parapet. A weir crosses the Vltava upstream. |
| Nerudova climb, 16.48 km | Real 02, 10, 14 and 15. Games 01, 03 and 05. | Beyond a red and cream tram in Malá Strana, the rider follows dark lanterns, enamel street plates and carved house signs up a lane of granite setts. Two yellow gables rise above the sign of the Two Suns. |
| Hradčany overlook, 21.18 km | Real 09–12, 14 and 15. Games 02, 04 and 05. | Above the terrace, a rose window and three pointed doors sit between the western towers of St Vitus. The copper crown of the south tower stands above the palace and rows of tiled roofs. |

Use a fan-shaped granite sett pattern scaled to the lane and a finer mosaic on each pavement. Keep open arches under the deck, stone plinths between pedestrians and the parapet, and let the rider see the river on both sides. The cathedral is a fixed group of spires and nave, with palace wings and smaller roof rows below. Use ride time for bubbles, the Orloj procession, the boat, swans, gulls, mill wheel and tram. Reuse materials and release all resources on leaving the course. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035 and docs/worlds/prague/SOURCES.md.

## The Poggio (#2190)

Along the opening Aurelia the Ligurian Sea is on the rider’s left. Climb away from it through glasshouses on terraces, crest beside the church, then lose the elevation on a physically winding descent toward the Via Roma straight.

| Rider view | References | Design |
| --- | --- | --- |
| SS1 Aurelia, 0.08 km | Real 03, 04, 08, 10 and 15. Games 02 and 05. | White mainsails and bright spinnakers move across the Ligurian Sea beyond the palm promenade. |
| Capo headlands, 1.84 km | Real 05–07, 11 and 14. Games 04 and 05. | The road hugs a concrete gallery below a white lighthouse and its red keeper’s house. |
| Flower terraces, 4.82 km | Real 01, 02, 06 and 12. Games 01 and 03. | Tricolour lettering and flower beds pass below vented glasshouses on stone terraces. |
| Summit church, 7.15 km | Real 02, 09, 12 and 13. Games 01 and 02. | The pale church front overlooks a paved gathering place with a rust-coloured bicycle monument and waving flags. |
| Walled descent, 8.38 km | Real 01, 05, 11, 12 and 14. Games 03 and 05. | A descending bend passes an olive terrace, metal guardrail and blue bus stop sign above the sea. |
| Via Roma sprint, 11.41 km | Real 03, 08–10 and 15. Games 02–04. | A digital clock hangs under the white finish gate between distance boards, crowd pens and balconied façades. |

Keep the headlands fixed in world space and show gaps between ridges. Break up the glasshouse roofs with repeated ribs and rows of flowers. Use a local mesh for the campanile and individual rows of shops on Via Roma. Animate sails, whitewash, a summit tricolore, finish pennants and overhead digits on the ride clock. Apply elapsed time only to visible actors. Hold a stationary pose for reduced motion. Share materials and release the course resources on exit. Compare both sampling locations with Caribana. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035, and docs/worlds/poggio/SOURCES.md.

## Prospect Park (#2193)

See [the autumn photo study and six HUD mocks](../../../worlds/prospect/scenery/README.md). Use the wider inner pedestrian lane and narrow outer walk to separate runners from the central cycling route. Keep riders away from the centre line, where the player bike travels. Show striped paint, a matched pair of yellow signals, brownstone rooflines, a lit clearing on Long Meadow and the bronze horses against the sky.

Place the disc in the dog's path, swing the pan under a produce tent and put a blue boat in front of the bridge. The swan family crosses the reflections of the landing below the Boathouse's nine arched bays. Use local lap distance for visibility and absolute workout distance for the HUD. Read the ride clock for motion. Blend the chase view into each landmark and back to the road without turning behind the rider.

Use two laps of the same 6.2 km park drive. One hill rises toward the plaza each lap, with the lake and Lullwater at the low end of the loop. The individual workout stages keep the historical class timing across the lap line. Reuse the autumn scene’s lane paint, runners, green benches and cast-iron lamps as visual cues.

| Rider view | References | Design |
| --- | --- | --- |
| East Drive beneath the canopy, 0.08 km | Real 01–04 and 12. Games 01 and 04. | Lane markings separate runners from the weekend pace line. Trees cast broken shadows across the asphalt. Iron park lamps mark the curve ahead. |
| Long Meadow, 1.24 km | Real 02, 03, 06 and 12. Games 02 and 03. | The near canopy opens onto a broad lawn. A dog chases a pale disc past picnic blankets while a runner passes the line of green benches. |
| Grand Army Plaza, 2.86 km | Real 01 and 10. Games 01 and 05. | The arch has one deep opening, paired pillars, bronze reliefs and a crowning quadriga. Brownstone stoops and apartment roofs mark the Brooklyn edge. |
| Weekend market, 4.06 km | Real 01, 13 and 14. Games 03 and 05. | People queue between rows of canvas tents and food trucks. The stall counters, hanging signs and stacked crates sit below the riders’ sightline. |
| Prospect Park Lake, 5.13 km | Real 05–07 and 11. Games 02 and 04. | Willows bend over the shore. Swans leave wakes across the lake and the green iron bridge spans the narrow end of the water. |
| Boathouse on the Lullwater, 11.92 km | Real 07–09 and 15. Games 01 and 04. | Two storeys of white terracotta stand above their reflection. A red roof, repeated round arches and the waterside balustrade frame the Audubon Center. |

Place each landmark once in the physical landscape and revisit it on the second lap. Set the Boathouse across the water behind an unbroken band of reflections. Keep brownstone façades at the edge of the canopy. Instance hardwoods and market figures, and drive the runner, dog and swan from ride time. Dispose of their geometry, textures and materials on exit. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035, and docs/worlds/prospect/SOURCES.md.

Rider feedback in [#920](https://github.com/QuinntyneBrown/ride/issues/920) praises the existing Prospect Park look and feel. Preserve its early-autumn morning light, marked lanes, Long Meadow weekend activity, quiet lake and brownstone backdrop. The existing scene in `world-prospect.ts` repeats those props every 380 m. The native race needs a full drive where the same arch and Boathouse return at the same place each lap. Keep the separate World Ride scene available to its current callers.

## Prairie Paceline (#2192)

The starter catalogue entry already loads courses/prairie.glb. Keep the measured elevation and every stage boundary from the existing native course. Replace the winding horizontal alignment with the long, straight Route 9 corridor. Retain its warm farmland palette, barns, round bales and roadside fencing.

| Rider view | References | Design |
| --- | --- | --- |
| Route 9 shoulder, 0.08 km | Real 01, 03–05 and 09. Games 01, 03 and 04. | A dashed yellow centre line converges with the gravel shoulders. Wind-tossed wheat, wooden poles and wire fences slide past in the foreground. |
| Wind farm service road, 2.48 km | Real 02, 04–07, 11 and 15. Games 01 and 02. | Several rows of three-blade turbines turn above the ridge. A near tower, fenced service track and distant rows show scale and parallax. |
| Canola quarter section, 5.21 km | Real 05 and 07–10. Games 03 and 04. | Rectangular canola and wheat fields meet along a straight service track. A swath of wind-bent flower stems catches the low sun beside the road. |
| Farmyard and bales, 8.74 km | Real 01, 03, 09 and 10. Games 01 and 03. | A red barn, corrugated grain bins and straw bales sit beside a shelterbelt. Power wires sag from the double crossarms above the fence. |
| Railway grain elevator, 12.61 km | Real 12–14. Games 02, 04 and 05. | The square elevator and its headhouse rise above the track, loading annex and hoppers. Weathered timber, a painted place name and the rails show the scale of the town. |
| Last prairie crest, 17.96 km | Real 04–10 and 15. Games 01, 04 and 05. | A shallow crest reveals turbines behind a second ridge. Cumulus and high cirrus fill the amber sky above fence and field shadows. |

Stage turbine rows at distinct distances along both ridges. Taper each tower and blade. Use one shared rotor geometry, a bounded near-verge cluster and far clouds driven by the ride clock. Bake field rows and the shadow beneath every farm building. Give the roadside elevator a trackside loading wing and grain hoppers. Release geometry, materials and textures on route exit. See the performance-budget design, ADRs 0021, 0023, 0030, 0034 and 0035 and docs/worlds/prairie/SOURCES.md.

## Provence Lavender (#2194)

Use the [July field notes](../../../worlds/provence/README.md#july-on-the-plateau) for materials, scale and place names. Ease the chase view towards each landmark and return it to the road before passing. Keep the vehicle wheels on the field. Align the three cutting heads with the standing lavender and lower the flower layer behind each head to reveal the green foliage. Keep the frame between the hands of the beekeeper. Give the market a round fountain with four arcs of moving water. On the ridge, place the clock above the square tower in front of the bell cage. Freeze secondary motion on pause or reduced motion.

Map Select restores the historical GCN class. Race Setup passes the same course to the lazy renderer and the HUD. Set the public Blender road on the rolling Valensole plateau, with an open view along the rows from the very first turn.

| Rider view | References | Design |
| --- | --- | --- |
| D8 plateau road, 0.08 km | Real 01–04, 10 and 11. Games 02 and 05. | A harrier glides over alternating wheat and raised purple lavandin. Broken centre dashes, golden grass, a small stone cabanon and a single spreading almond tree lead the eye to the blue limestone ridges. |
| Stone mas and almond tree, 3.31 km | Real 04–08 and 14. Games 01 and 03. | A gravel track leads past paired cypresses to the blue shutters and tiled eaves of a limestone mas. Beyond its low wall, silver olive trees stand in rows. A dry stone borie sits across the road. |
| Apiary among the rows, 6.44 km | Real 02, 06, 14 and 15. Games 03 and 05. | A veiled beekeeper lifts a frame above open honey supers. Bees circle mismatched blue, cream and amber hives between the lavender and sunflowers. A timber stall with pink lanterns sells the honey. |
| Mechanical harvest, 9.63 km | Real 02, 12–14. Games 02 and 03. | A lime and cream harvester gathers three rows at once. The reel turns and green stubble trails behind the cutting heads. A tractor keeps a high trailer under the chute. Round straw bales rest in the next field. |
| Valensole market square, 13.72 km | Real 04, 08, 09 and 11. Games 01, 03 and 04. | Four streams fall into the circular basin beneath a carved urn. Plane trees shade the market and striped awnings. The rose window, tiled belfry and iron clock tower of Saint-Blaise rise behind the rooftops. |
| Puimoisson ridge, 17.96 km | Real 03–07 and 09–11. Games 02, 04 and 05. | A blue balloon drifts above stepped ochre houses and a pointed gateway. The square tower of Saint-Michel carries a clock, an open iron bell cage and a pennant above the last rows of sunflowers. |

Use raised rounded rows and warm gaps of bare soil close to the rider. Merge them into larger planted blocks over distance. Keep the Verdon edge and Alpine backdrop fixed behind village roofs and isolated tree silhouettes. Instance verge flowers, bees and harvest reel parts, animate them on ride time, and dispose of textures and geometry on exit. Verify the submitted frames on the plateau and through the busiest market approach. See ADRs 0021, 0023, 0030, 0034 and 0035, the performance-budget design and docs/worlds/provence/SOURCES.md.

## Andalusian White Villages (#2195)

Use one Blender course for the opening olive road, the lake descent, the limestone climb and the bridge deck. Map Select restores the historical class and the HUD draws its profile from the exported road samples. The villages are a compressed riding itinerary across Andalusia.

| Rider view | References | Design |
| --- | --- | --- |
| Olive road, 0.08 km | Real 01, 04, 14 and 15. Games 01 and 02. | A grey Andalusian donkey lowers its muzzle to a stone trough beneath silver olive branches. A striped rug, paired panniers and low plaster piers mark the entrance to the white mill yard. |
| Zahara de la Sierra, 3.42 km | Real 02, 03, 08 and 09. Games 01 and 04. | A limestone crag carries the square keep high above tiers of white houses. A blue and white spire breaks the roofline. Striped cloth stirs beside a lamp fountain on the terrace. |
| Zahara-El Gastor reservoir, 6.21 km | Real 03, 08 and 09. Games 01 and 05. | A tandem kayak passes the rental pontoon. Its two paddlers lean forward together as their blades catch the turquoise water. Rough red banks divide the green headlands. |
| Grazalema pass, 10.66 km | Real 01, 04, 10 and 15. Games 01 and 03. | Merina sheep graze on the verge beneath the clock tower. Dark green pinsapos frame the stone belfry and staggered façades, with exposed limestone beds high on the ridge. |
| Puente Nuevo and El Tajo, 15.47 km | Real 11–14. Games 03 and 04. | Three upper arches and one low river arch bridge a sheer gap below Ronda’s pale terraces. A griffon sails past a flock of red-billed choughs above the white water. |
| Olvera white streets, 20.91 km | Real 02, 05–08, 12 and 15. Games 02–05. | Red geraniums frame the iron balconies over the cobbles. Two octagonal belfries and their lanterns rise above the plaza. A bell swings across one opening while the castle crowns a second outcrop. |

Keep the masonry bridge fixed in the gorge, visible from its approach before the rider crosses the same deck. Place the castle above the roofs and give the white walls hard shade beneath every ledge and balcony. Reuse the silhouettes of the near olive trees on the distant terraces. Drive the boat, bird and bell from ride time. Bound the moving actors and release all course geometry, materials and textures on exit. See ADRs 0021, 0023, 0030, 0034 and 0035, the performance-budget design and docs/worlds/pueblos/SOURCES.md.

Set the trough across the orchard turnout. Keep the donkey’s hooves on the same paving throughout the drinking cycle. Rotate the neck and head together to lower the muzzle just to water level, tip each ear separately and ripple the surface under the nose. Where the road overlooks Zahara, put the keep on exposed limestone and shape a stepped street below it, with white walls, dark shutters and clay tiles in staggered rows. Keep the upper edge of the fabric fixed while the hem responds to the wind.

Place the rental gangway and floating berths at reservoir level. Keep the kayak in open water, with the stern trailing a short wake. Offset the rear paddler’s stroke just behind the front. Turn shoulders into each stroke, then pull the lower blade from feet to hips. Beyond the lake, set Grazalema’s small clock above the three town hall arches. Keep the stone belfry distinct from Zahara’s tiled spire. Let the sheep drop their heads independently, their feet remaining on the grass as their bells swing.

Build the upper arches, lower river arch and deep barrel vaults in sandstone. Put staggered hotel terraces on the rock shoulders and a broken cascade below. Let the red-billed birds bank in a tighter circle than the larger, pale-necked griffon. On Olvera’s approach distinguish the church by its two lanterns and dome. Hang the bell inside one open bay and let the clapper lag the bell’s swing. In both landscapes retain the lane edges and return gently to the chase view.

## Old Québec (#2196)

Set the lower town at the foot of a fixed château cliff. Two circuits climb to the stone ramparts and return to the same cobbled square. The catalogue holds the historical class and shares the road elevation with the HUD.

| Rider view | References | Design |
| --- | --- | --- |
| Place Royale, 0.08 km | Real 01, 12, 13 and 15. Games 01 and 04. | Two blue oculi shine above the doors of Notre-Dame-des-Victoires. The stone square meets a row of dormers, shuttered windows and autumn planters. |
| Petit-Champlain and the steps, 1.08 km | Real 04–07 and 12. Games 01, 02 and 04. | Twin glass funicular cars pass above the yellow frames of Maison Louis-Jolliet. Red café umbrellas and round lamps climb the green rails of the Escalier Casse-Cou beside the shops. |
| Côte de la Montagne, 2.26 km | Real 01, 02, 04, 08 and 14. Games 02 and 03. | A stone retaining wall and tall, narrow houses frame the climb. The brick wings, dormers and copper spires of Château Frontenac rise above the trees. |
| Porte Saint-Louis, 3.39 km | Real 03, 04 and 09. Games 02 and 04. | A round turret overlaps a square tower at Porte Saint-Louis. Pale limestone outlines the wide road arch and a separate footway under the battlements. |
| Terrasse Dufferin, 4.63 km | Real 08, 10, 11, 14 and 15. Games 03 and 05. | Iron arches carry the striped roof of the Victoria kiosk above the timber deck. The blue and white ferry moves below a wooded bluff and the skyline of Lévis. |
| Porte Kent and the ramparts, 12.17 km | Real 03, 08, 09 and 15. Games 01, 04 and 05. | A square tower with a steep copper roof straddles the footway at Porte Kent. A projecting stone balcony faces the tower across the low road arch, framed by gold and red maples. |

Join the five landmarks that move to the ride clock. Keep the cars level on parallel 45° guideways and ease each independently at both stops. Use the yellow windows and lettering of Maison Louis-Jolliet as the lower station. Compress the incline, crossing and skyline to fit the circuit. Keep the road, video, splits and target resistance unchanged.

Frame the single central tower from each bend with low roofs and clearings in the maples. Make the gate openings and boardwalk plane actual geometry. Place the ferry below the terrace on the river. Merge distant stone frontages, limit moving flags and signs to their local groups and release their resources when leaving the race. See ADRs 0021, 0023, 0030, 0034 and 0035, the performance-budget design and docs/worlds/quebec/SOURCES.md.

## La Redoute (#2197)

Restore the historical GCN class through Map Select. Preserve the existing World Ride scene’s painted names, campervans, forest, frites stall and concrete viaduct in the native race. The full timed itinerary traverses the valley before the short, steep climb above Remouchamps. Sample the same road for the rider, camera and HUD profile.

| Rider view | References | Design |
| --- | --- | --- |
| Remouchamps church, 0.08 km | Real 06, 07 and 13–15. Games 02 and 04. | Remouchamps opens between stone shopfronts, iron awnings and the square clock tower. A regional train crosses the masonry arches beyond the village. |
| Amblève pastures, 5.43 km | Real 08, 10–12, 14 and 15. Games 01 and 03. | A calf stands beside the grazing herd in the Amblève pasture. Wire fences, hay bales and a lime baler lead towards the stone farm. |
| Campervan approach, 11.64 km | Real 01–05 and 11. Games 02 and 05. | Motorhomes stand behind camping chairs, bicycle racks and tricolours. A yellow frites kiosk and an orange waving hand mark the crowd at the verge. |
| Painted wall, 12.57 km | Real 01–05, 08 and 09. Games 01–03. | Repeated white PHIL lettering climbs between blue-jointed barriers. An angled cardboard sign and waving flags rise above the cheering crowd. |
| E25 crossing, 13.39 km | Real 01, 06, 08, 11 and 13. Games 01, 04 and 05. | A bike-laden team car crosses the E25 deck on tall concrete piers. Green steel bracing spans the road under twin-headed lights. |
| Redoute summit stone, 15.56 km | Real 08–10, 12, 14 and 15. Games 03–05. | A bike rests by the broken crown of the La Redoute memorial. Two bolted plaques face the road above the turnout and the wooded Amblève valley. |

The [field notes and six HUD studies](../../../worlds/redoute/scenery/README.md) separate the lower railway from the upper motorway. Retain the existing 16 km training road. Use the pale square church tower, slate roofs and railway arches to establish Remouchamps. Open the wooded bank into grazed and mown fields. Keep the race weekend camp along the approach and leave room for the painted names beneath the rider. Frame the chipped stone on grass so that the double plaque and the valley both read at the crest. Lay the road surface and adjacent verges at the same sample stations to keep the edges closed.

Bake the buildings, parked bikes, terrain and E25 girders in Blender. Keep the moving train on its track and the support car on the deck. Use the same ride clock for the cow’s head, calf’s ears, mitt, sign, cloth and both vehicles. Hold animation on pause and in reduced motion. Only draw each group close to its landmark. Release its buffers, materials and textures on exit. Keep the chase camera centred on the rider and ease the sightlines between landmarks. See ADRs 0021, 0023, 0030, 0034 and 0035 and the performance budget.

## Rome Colosseum Loop (#2198)

Lay the avenue and Palatine return as one closed course under three circuits of the historical class. The start faces the marble monument before turning onto Via dei Fori Imperiali. Place the amphitheatre in fixed world space at the far end, so approaching, passing and looking back reveal different faces of the same structure.

| Rider view | References | Design |
| --- | --- | --- |
| Piazza Venezia, 0.08 km | Real 01, 02, 05 and 13. Games 01 and 04. | Two Italian flags ripple in front of the Vittoriano. A rider in a straw boater pedals a penny-farthing past the marble stairs, bronze horse and two rooftop chariots. |
| Trajan’s Market, 0.52 km | Real 01, 02, 11 and 12. Games 01 and 02. | A violinist draws the bow beside an iron railing. Behind the player, the brick market curves below the leaning Torre delle Milizie. Broken columns rise from the sunken Forum. |
| Via dei Fori Imperiali, 0.91 km | Real 01–05 and 08. Games 02 and 03. | An arc of starlings sweeps over the Colosseum beyond the lamps and umbrella pines. Three open tiers carry a high attic with square windows and projecting stone brackets. |
| Arch of Constantine, 1.37 km | Real 08–11 and 15. Games 03 and 04. | A visitor raises a phone to photograph three open passages. Eight detached yellow columns carry draped figures around an inscribed attic. Paired medallions sit above the smaller arches. |
| Via di San Gregorio, 2.21 km | Real 04–07 and 14. Games 02 and 05. | A helmeted rider on a red scooter passes a white taxi on the side road. Tall pines, a separate cycle path and worn brick aqueduct arches frame the turn toward the Circus Maximus. |
| Piazza del Colosseo, 11.15 km | Real 03, 08–10 and 15. Games 01, 03 and 05. | On lap three a guide points past a bright parasol to the exposed inner arcade. Pale blocks trace the missing outer rings. A low iron fence separates the group from the travertine piers. |

Model the amphitheatre openings through the masonry and vary the surviving outer rim by sector. Bake travertine shadow, brick runoff and fan-pattern basalt at physical scale. The fixed skyline and middle-distance Forum terrace stay visible through turns. Batch pines, architectural repeats and pedestrians by local visibility. Advance the guide, Vespa and taxi on ride time and release their owned resources on exit. See ADRs 0021, 0023, 0030, 0034 and 0035 and the performance-budget design.

On the first bend, aim across the stepped plaza at two raised end pavilions and the sixteen-column portico between them. Keep the flagpoles and parade on the pedestrian side of the kerb. The large wheel of the penny-farthing drives both cranks. A bent steel spine connects it to the small rear wheel, which turns faster over the same distance. The rider’s feet follow opposite pedals through the full stroke. At the market, keep the eleven lower shop bays and their arched upper windows visible behind the violinist. The bow travels across the strings with the hand and elbow. Give the player an open case and space on the walkway. Freeze the performances with the ride clock, including on laps two and three.

Set out eighty bays around the amphitheatre, with three orders of arches below a solid attic on the surviving outer face. Alternate the upper windows and group the mast brackets in threes. Open a long break toward the road, expose the inner passages and continue the lost piers as low blocks. Keep the two ends of the wall distinct. Add a murmuration above the avenue that contracts, banks and spreads back out in a travelling wave. Time the bank and wing poses with the ride. At the bend, turn gently toward the guide, whose free arm lifts to indicate the ruins while the parasol tilts in the other hand.

Build Constantine’s arch as three open passages beneath a deep attic. Use 25.7 by 7.4 m for its plan and 21 m for the height. Put four figures over the lemon coloured columns on each face and dark red stone behind the paired roundels. Join the visitor’s hands to the phone throughout the lift. On Via di San Gregorio carry the GRAB path past broken arches and place the motor traffic on a separate service loop outside the race corridor. Rotate tyres by distance travelled, bank the scooter into turns and keep the rider’s hands on the bars. On the return, distinguish the long grassy Circus from the round temple, seven-storey brick campanile and inhabited upper floors of the Theatre of Marcellus.

## Route 66 Desert (#2199)

Use the [Arizona field notes](../../../worlds/route66/README.md#across-northern-arizona) for the order and scale of the landmarks. Change the terrain from pale banded cones and tawny grass to rocky cuts with low yucca. Move the double stacks along the railway behind the court. Roll the whitewalls in proportion to travel. Plant each burro hoof during stance and lift it on the return. Drive all motion from elapsed ride time. Ease each camera turn back to the road while its subject is still ahead.

Set the Arizona towns in east-to-west order on a condensed 8 km course. The Painted Desert opening runs straight before the later bends of the Black Mountains. Keep the existing highway shields, rhyme boards, two-tone cars, diner neon, poles and tumbleweed in the native race. Align each stage to the original class and sample the road elevation for the HUD.

| Rider view | References | Design |
| --- | --- | --- |
| Painted Desert highway, 0.08 km | Real 01, 02, 04 and 06. Games 01, 04 and 05. | Frame a worn shield between fluted badlands. Put a wheel-less sedan on the old alignment, a tumbleweed in the wind and unstrung poles on the skyline. |
| Holbrook Wigwam Motel, 1.16 km | Real 02, 10 and 11. Games 01 and 05. | Look left past the green office sign to fifteen white, zigzag-trimmed cabins around a gravel court. Stagger the parked cars so a freight train is visible through the gaps. |
| Seligman boardwalk, 2.64 km | Real 06 and 11–14. Games 02 and 03. | Follow five rhyme boards to the Snow Cap cones and pennants, then the barber pole and the Rusty Bolt opposite the motels. |
| Hackberry General Store, 3.86 km | Real 06, 09 and 12. Games 02 and 04. | A red flying horse rises above the corrugated canopy. Leave room between the shade trees for the pump island, hoses and an open roadster. |
| Kingman chrome diner, 5.13 km | Real 07, 08 and 11. Games 01, 04 and 05. | Show the turquoise diner with two pink rooflines, a jukebox sign, picnic benches, red booths and chrome stools. A finned coupé passes on the way to Locomotive Park. |
| Oatman and Sitgreaves Pass, 7.26 km | Real 03, 05 and 13–15. Games 02, 03 and 05. | Pass Cool Springs and wind between dark rock cuts. Follow two burros beside the hotel arcade and timber boardwalk below the jagged skyline. |

Keep mesas fixed in world space. Use physical ledges and sediment bands, baked sun and shade, fine cracked asphalt and dusty shoulders. Model the white motel cones, cars, pump globes, diner counter and false-front boardwalks. Batch roadside plants in sections and move the car, tumbleweed and burro on ride time. Release their owned resources on exit. See ADRs 0021, 0023, 0030, 0034 and 0035 and the performance-budget design.

## Saguaro Desert (#2200)

Set Cactus Forest Drive on a closed physical route under the full historical workout. Keep the park sign, roadrunner, distant hot-air balloon, many-armed saguaros and ocotillo from the existing ride. Use the same continuous elevation for the road, rider and HUD.

| Rider view | References | Design |
| --- | --- | --- |
| Cactus Forest Drive entrance, 0.08 km | Real 01–03 and 06. Games 01–03. | A cream Saguaro National Park monument and stepped stone pier lead into the fee kiosk and low visitor centre. Slender saguaros rise from flowering shrubs. |
| Dawn cactus stand, 1.21 km | Real 07–09, 11 and 14–15. Games 03 and 04. | A Harris’s hawk turns on the crown of a ribbed saguaro. A striped balloon lifts above blue-grey foothills while long shadows cross the road. |
| Sandy wash crossing, 2.68 km | Real 01, 03–05 and 13. Games 02 and 05. | A roadrunner strides along the shoulder of a sandy wash. A yellow warning sign and low courses of rough stone mark the culvert between tilted bands of gneiss. |
| Cactus forest rollers, 4.81 km | Real 03, 10–13 and 15. Games 02–05. | A Gila woodpecker probes the side of a saguaro at the Desert Ecology Trail. Prickly pear, cholla and scarlet ocotillo grow beneath flowering palo verde. |
| Javelina picnic ramada, 7.32 km | Real 02, 04–05, 10 and 13. Games 01 and 05. | A pair of Gambel’s quail steps past bollards and stone picnic furniture. A ribbed metal roof on slender supports shelters the tables at the Javelina pullout. |
| Rincon overlook, 9.74 km | Real 03–05, 08–10 and 14–15. Games 02–04. | An overlook frames distant layers of the Rincon Mountains. A windmill and two water tanks recall Deer Camp in the valley before the return to the entrance. |

Separate the near ribbed trunks and crooked arms from the distant silhouette belt. Shape continuous sandy arroyo banks below the culvert, bake long morning shadows onto the rocky ground and keep the roadway clear. Grade the sky from warm horizon to clear blue and place fixed rugged mountain ridges on both sides of the basin. Batch local vegetation and dispose of owned resources when leaving the course. The eastern district's metal picnic roof and the Deer Camp windmill are drawn from the [field references](../../../worlds/saguaro/SOURCES.md). This loop compresses the geography. The windmill and distant balloon are scenic cues.

- Given the dawn stand or the Desert Ecology Trail, when the rider pedals, then the balloon changes altitude or the woodpecker moves its bill beside the nest hole. The five moving landmarks keep their pose on pause and move again on resume. Reduced motion holds each at its initial pose.
- Given Saguaro Desert in the catalogue, when the rider chooses this race, then the thumbnail and larger photo keep the cyclist in frame. Once the simulated race is loaded, losing the connection still lets the rider finish and see the offline XP note.

See ADRs 0021, 0023, 0030, 0034 and 0035 and the performance-budget design.

## Rio Sambadrome (#2201)

Place one fixed 700 m avenue between the stands. Three complete laps of 1,866⅔ m return around the outside of the parade; the final straight completes the 6.3 km class at the white arch. Align every pass, stage and movement to the same rider distance.

| Rider view | References | Design |
| --- | --- | --- |
| Marquês de Sapucaí, 0.08 km | Real 02, 07, 11 and 13–15. Games 01 and 03. | An orrery rises above the first carro. Banks of white and coloured lights pick out the runway between blue rails, speaker stands and tiered boxes. |
| Feathered alas, 0.21 km | Real 01, 07–11. Games 02 and 04. | Spinning baianas spread their white and turquoise skirts in front of the feathered alas. Gold trim picks out the turns against the concrete. |
| Carros alegóricos, 0.34 km | Real 01–06 and 12. Games 03–05. | A macaw opens long blue wings above a gold breast on the illuminated carro. The bend of its dark bill frames a white cheek. |
| Bateria, 2.34 km | Real 07–09 and 11. Games 01, 02 and 04. | Drummers in matching plumes lift their padded mallets and damp the surdos with the opposite palm. The drum rims and tension rods catch the light. |
| Mestre-sala and porta-bandeira, 4.29 km | Real 03, 05 and 07–11. Games 02–04. | The porta-bandeira presents a radiating blue and white flag with a gold centre. The mestre-sala raises a hand to salute it. |
| Praça da Apoteose, 6.25 km | Real 01, 02 and 12–15. Games 01, 03 and 05. | The stands open to Praça da Apoteose. A slim stem suspends a broad acoustic plate beneath the illuminated arch, with Catumbi’s bell tower and hillside lights behind. |

Use the [rider comparisons and source notes](../../../worlds/sambadrome/scenery/README.md) for the colour rhythm, costume silhouettes and the shoulder of the arch. Keep four passes aligned to one avenue. Separate the low sound towers from the banks of lamps above the terraces. Leave the carriageway clear below the suspended plate. Place the four moving details on visible articulated groups and freeze their transforms with ride time.

Model Niemeyer’s arch as a continuous sculptural span with clear air under its two openings. Build original carros alegóricos with stepped decks, large figures and lamps. Use batched crowd bands along the stepped stands and animate individual foreground performers, surdo mallets and the couple’s actual cloth banner on ride time. Bake pools of coloured light and bound the confetti particles. Keep the Rio ridge and hillside windows fixed beyond the outer streets. Dispose of owned GPU resources on exit. See ADRs 0021, 0023, 0030, 0034 and 0035, Caribana’s screenshots and performance-budget design.

## Santa Monica Pier (#2202)

The 8.85 km beach course follows an undulating concrete ribbon north to one fixed pier. Preserve the previous ride’s turquoise lifeguard towers, wheel, coaster, Pacific surf on the left and palms and hotels on the right. The bike path stays at beach level beneath the elevated access to the pier. The HUD samples the same road elevation.

| Rider view | References | Design |
| --- | --- | --- |
| Marvin Braude beach path, 0.08 km | Real 01, 02, 11 and 12. Games 01 and 04. | A striped crossing and a line of low bollards separate the walkers from a cyclist on a beach cruiser. The broken yellow stripe bends between low dunes and fan palms. |
| Lifeguard tower, 1.86 km | Real 03, 04, 09 and 11. Games 01 and 02. | A flag streams above a blue timber hut with sloping windows, numbered rails, a long ramp and a rescue board. A red pickup sits in the sand beyond its cross-braced legs. |
| Pacific breakers, 3.21 km | Real 06, 08, 10 and 11. Games 01 and 02. | Staggered foam lines break over the edge of the wet sand. A paddleboarder in teal dips a blade and pulls it back beside the board. |
| Palisades palms, 5.06 km | Real 01, 02, 11, 12 and 14. Games 03 and 04. | A skater pushes off on quad wheels beside the rider. A spiral footbridge curls above the highway and the top of the bluff carries a line of palms. |
| Pacific Park, 8.49 km | Real 05–08 and 15. Games 03–05. | Red and gold gondolas stay level as the Pacific Wheel turns. Passengers sit beneath the canopies. A five-car train banks into a turn on the West Coaster. |
| Yacht Harbor and Route 66, 8.80 km | Real 05–08, 13 and 15. Games 03–05. | The trail shield stands below a blue and gold arch with lit trim. Warm stucco turrets and blue window arches rise above the pier. Timber piles frame the path through the shade. |

Build the timber deck, cross-braces and piles in place. Mount the rotating wheel on its axle with gravity-upright cars. Drive the coaster train along the actual fixed track and animate the skater, cruiser and surf from ride time. Bake plank wear, salt residue and sand drifts. Batch palms and beachgoers by distance, keep a bounded surf band, and release owned geometry and materials on exit. See ADRs 0021, 0023, 0030, 0034 and 0035 and the performance-budget design.

At the first beach crossing, tuck the cycle path between a separate walkway and the hotel frontage. Show the cruiser rider pedalling around the crank with both hands on the raised bar. Keep the wheels on the ground and out of the racing line. At the next view, lift a striped flag above the tower and let the free edge follow the moving fabric. Keep paths and signs clear of the rider and the chase camera.

Keep the surf low and stagger the crests in the shallows. Show the blade entering at the front of the board, pulling towards the feet and clearing the water. Bank the upper body of the skater towards each loaded foot, then lift the free skate. Follow the coast through the view change. The camera should keep pointing along the route even as the rider leaves a landmark behind.

Set the wheel in its supports, with 40 spokes and 20 hanging cabins. Keep passengers upright as the wheel gains speed. Tilt the cars through the curves of the fixed coaster. At the final approach, connect the elevated sign to its stepped gold supports, keep the shield beside the bike lane and leave a clear window beneath the timber beams. The camera should carry forward through the finish.

## Sea Point, Cape Town (#2203)

Use [the waterfront study](../../../worlds/seapoint/README.md#riding-the-atlantic-seaboard) to compress the landmark sequence onto the two 4,225 m laps. Vary the grass verge to fit the rock pool and recessed swimming deck. Keep the walk continuous behind the swimmers. Step small houses up the inland slope but leave a view above their roofs. Keep the six existing targets and ease into and away from each view, checking the rear tyre against the tablet HUD.

Use a bent knee and opposing arm for the runner. Roll the swimmer into a crawl recovery along a lane. Bank the tandem canopy over the hotel lawn, arc dolphins through the water by the kayak beach and turn the wheels beneath the blue locomotive. Sample each pose from elapsed ride time, including on lap two. Batch nearby actors, reuse geometries and release them on exit.

Issue #908 praised the previous scene. Preserve its breaking Atlantic surf, Lion’s Head, Table Mountain, green seafront lawns and square diagonally striped lighthouse. The catalogue selects the native course from Map Select. Each 4.225 km circuit shares fixed scenery, a northbound seaside leg and a southbound inland return. Use sampled physical elevation throughout the race and HUD.

| Rider view | References | Design |
| --- | --- | --- |
| Sea Point Promenade, 0.08 km | Real 01, 05, 09 and 14. Games 01 and 03. | Beach Road runs beside a green lawn, broad concrete footway and metal seawall rail. Walkers, runners and a dog share the promenade. |
| Atlantic rock pools, 0.69 km | Real 03, 04, 10 and 11. Games 01 and 04. | Atlantic breakers fold over exposed dark rock shelves. Green kelp fringes sheltered blue tidal pools below the rail. |
| Sea Point Pavilion, 1.13 km | Real 05, 06, 09 and 14. Games 02 and 04. | The outdoor seawater pool sits between the promenade and the ocean, with swimming lanes, railings and a stepped spectator terrace. |
| Green Point Lighthouse in Mouille Point, 1.94 km | Real 07, 08 and 14. Games 02 and 05. | The square Green Point lighthouse has diagonal red stripes, a red cornice, railed gallery and glazed lantern with a white dome. Short buildings cluster around its base. |
| Lion’s Head and Signal Hill, 3.02 km | Real 02–04, 08, 14 and 15. Games 01–03. | The inland return looks up past palm trunks and the projecting balconies of white flats. A pointed granite cap rises above the long green shoulder of Signal Hill. |
| Table Mountain, 7.87 km | Real 01, 08 and 15. Games 02, 03 and 05. | The flat summit and near-vertical sandstone faces of Table Mountain show past a gap in the apartment rows. A low tablecloth cloud spills over the ledge. |

Build the fixed peaks as layered, faceted terrain with a broad Atlantic horizon. Model the lighthouse balcony and lantern, individual rock ledges, pool coping and balcony recesses. Use instancing and shared meshes for the moving surf, runners and swimmers. Advance secondary movement on the ride clock and dispose all allocated meshes and textures on exit. Reference real-13 is from Hawaii and informs only the shape of a low breaker. Benchmark the loaded opening and busiest stretch as described in meet-performance-budgets. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Passo Sella (#2204)

The catalogue selects the single Passo Sella climb, 11.6375 km, independently of the four-pass Sella Ronda course. The previous generic scene supplied alpine colours and roadside posts. Use the architectural proportions and cliff layering of the repository’s Sellaronda models. Build both fixed massifs around this particular climbing road and set their scree feet into its terrain.

| Rider view | References | Design |
| --- | --- | --- |
| Larch wood, 0.08 km | Real 02, 12 and 15. Game 03. | A silver coach waits off the SS242 beside the yellow cycle lane. Larches and spruce frame the opening. |
| Numbered tornante, 2.46 km | Real 01, 02 and 04. Games 02 and 04. | A touring motorbike banks past a numbered bend, silver rails and black chevrons. |
| Hay barn and pasture, 4.92 km | Real 04, 12, 14 and 15. Games 01 and 03. | Cattle graze beside a log hay barn. Bright flowers and a split rail fence mark the pasture. |
| Sassolungo walls, 7.29 km | Real 01, 07–09 and 11. Games 01, 02 and 05. | A group of cyclists climbs beneath the three broken towers of Sassolungo and their pale scree slopes. |
| Città dei Sassi, 9.74 km | Real 10–13. Games 04 and 05. | White lift cabins climb from the timber station above angular boulders and the striped trail 525 arrows. |
| Passo Sella summit, 11.58 km | Real 05–07 and 14. Games 01 and 02. | The summit board faces the rider between the stepped Hotel Maria Flora and the gabled souvenir shop. |

Use the [photographic study and six rider views](../../../worlds/sella/scenery/README.md) for the buildings, signs and light. The pass compresses both approaches into one climb. Alternate pale ledges and recessed faces under the Sella plateau. Give Sassolungo separate needles and a broken apron of scree that continues below the horizon. The two mountain groups need to read in silhouette from the saddle.

Keep the route samples, workout, rider and controls unchanged. Bake fixed structures with the surrounding ground. Leave space beside the road for the lift, lay-by, grazing herd and hotel. The lift hangers follow parallel cables. The cabins stay upright and the return line descends. Let the cowbells swing as the heads lower. Drive the wheel angles from travel and keep the existing lean through the curve. In the normal chase, fade each glance back to the road before passing its target. Reduced motion keeps a forward view.

Reference signs show 2240 m and several historical names. Use the issue’s required bilingual 2244 m label with the proportions and painted finish of real-05 and real-06. Real-03 and real-09 inform regional road and stone character. Sample the same centre-line elevation in the HUD. Merge fixed scenery by distance, keep distant cliffs visible on Low and advance nearby road traffic and grazing poses on the ride clock. Release scene assets on exit. Measure opening and upper samples as specified in meet-performance-budgets. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Sella Ronda (#2205)

The existing native Sella Ronda is the baseline. At Corvara continue the road tangent back from 52 m through the grid and the full camera approach. Extend the last complete road segment past the finish to place the exit barriers without a reversal. Preserve the sampled elevations and distances. Retain its class, the centre line between these approaches, four distinct cols, sculpted limestone massif, regional villages, cableways and paraglider orbits. The API currently describes 11.7 km and 357 m, while the native course measures 11.65 km and 364 m. Align catalogue and HUD elevation to the measured course.

| Rider view | References | Design |
| --- | --- | --- |
| Corvara approach, 0.20 km | Real 03, 11 and 13. Games 02 and 05. | The road approaches Corvara’s church and timber balconies beneath the massif. A group of cyclists leaves the village ahead of the rider. |
| Passo Campolongo, 2.06 km | Real 03, 04, 06 and 07. Games 02 and 03. | The first col has a signed roadside refuge, a mown pasture and a ski-lift line rising clear of the roofs. |
| Arabba valley, 3.08 km | Real 03, 13 and 15. Games 02 and 05. | The plunge into Arabba ends at village windows and a church tower. The next ribbon of climbing tarmac can be traced against the meadow. |
| Passo Pordoi, 4.90 km | Real 09, 10, 12 and 15. Games 01 and 04. | The numbered Pordoi switchbacks climb to the pass refuge. Sass Pordoi and the snow streaks of Marmolada rise on opposite horizons. |
| Passo Sella approach, 7.44 km | Real 01, 06, 08, 11 and 12. Games 02 and 04. | Sassolungo rises ahead on the open approach. The road then bends past the touring motorbike and the summit sign at the col. |
| Passo Gardena, 10.10 km | Real 05–09 and 14. Games 03 and 05. | The last refuge and signed col lie among summer meadows above Selva. A banner moves in the wind beside the chapel and a chairlift traverses the slope. |

Preserve the geometry in sellaronda_kit, including the fixed central rock faces. Add local road wear and stone detail, readable pass faces, articulated cyclists and a banking motorcycle moving along the sampled road. Run the cloth and riders on the same clock as the lifts, with bounded batches and owned geometry disposal. Use real-02 only for hairpin sightlines because its source identifies Mallorca. Maintain the existing best-time ghost, class timing, controls and finish. Measure foreground bunch and high-pass traffic independently on the simulated tablet. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Serpentine, Hyde Park (#2206)

The existing SerpentineStreet repeats a 500 m section. Preserve its lakeside railing, jetty, lamps, swans and bridge. The catalogue entry for GCN Training’s 15 Minute HIIT Cardio selects a measured two-lap native scene with one bridge, one Lido and a physical shore. Long views across the water reveal the far bank and establish where the rider is on the second lap.

| Rider view | References | Design |
| --- | --- | --- |
| Boathouse jetty, 0.08 km | Real 05, 06 and 13. Games 01 and 03. | A timbered boathouse with a brick base stands above a wooden jetty. A blue pedalo carries two people past the moored fleet. |
| Deckchair lawn, 0.62 km | Real 03, 07, 11, 12 and 15. Games 02 and 03. | Two joggers pass a line of striped deckchairs on a path beside the road. Small groups of chairs turn towards the lake under the plane trees. |
| Bridge approach, 1.29 km | Real 01, 02, 04 and 10. Games 02 and 04. | A cormorant dries its wings on a post near the bridge. Five pale arches span the water under stone balusters and a projecting cornice. |
| South-bank Lido, 2.13 km | Real 05, 09 and 13. Games 03 and 05. | A clock turret rises over white columns and a café terrace. Beyond the white parasols, swimmers in bright caps move along a line of buoys. |
| Reed-edge birds, 3.04 km | Real 01, 06, 08 and 14. Games 01 and 03. | Black and white swans trail narrow wakes past the reeds. One bends down to feed. A grey heron watches from the bank. |
| Long Water vista, 4.51 km | Real 02, 04, 09 and 10. Games 04 and 05. | A rower feathers the blades above the lake. The ribbed Knightsbridge tower rises behind the bridge and tree line. |

Build the bridge from arch rings, spandrels, a parapet and cutwaters. Use a dark underside and a baked reflection at water level. Near the shore, articulated oars and swimming birds expose their actual pose to the simulated ride. Merge static deckchair frames and benches by section, instance original plane crowns, and keep the most distant skyline in one fixed mesh. Original artwork uses the reference folder for scale and light. Load course data on selection, dispose textures and geometry on exit and measure actual submitted frames for the opening and second bridge approach. ADRs 0021, 0023, 0030, 0034 and 0035 and the performance design govern those checks.

At 80 m and 3,398.75 m the jetty and gable stand behind the blue twin hulls. Animate the front rider’s legs around a shared pedal axle. At 620 m the joggers stay on a separate path between the tarmac and the chairs. Knees flex in recovery and the opposite arm swings forward. Pause freezes the pedal and stride phases. Keep moving parts together by geometry so each arm and leg needs no separate draw call.

Colour the Lido in weathered brick, chalk white and copper green. Rope off a swim lane, leave room for a timber jetty and metal handrails and animate alternating front crawl strokes. Place reeds and purple flowers along short sections of the waterline. Keep the two adult swans close enough to see the difference between their bills. Attach the head and bill to the end of the moving neck. Let the camera turn towards the water as each group approaches and return to the road before it passes behind.

Leave a clear margin between the near cutwater and the riding surface on both laps. Timber posts and sagging chains mark the water beneath the bridge. A cormorant spreads its wings in the foreground. In the wider view on lap two, place a seated rower facing the stern. Match the torso, hands and blades through catch, drive, extraction and recovery. The blades leave the water before they feather. Keep rowing boats clear of the hire jetty and swimming area. As the bike passes a nearby subject, ease the view back along the bank. Check the rotation as well as the rider’s position every 25 cm, particularly alongside the joggers.

## Seven Sisters Cliffs (#2207)

The previous world used rolling road defaults. Restore the historical GCN class to the catalogue. Two sets of seven efforts ride east along the chalk and return on a parallel downland lane after Belle Tout. Both look out on one fixed coast. Each summit opens a different view of the next chalk face.

| Rider view | References | Design |
| --- | --- | --- |
| Coastguard Cottages, 0.10 km | Real 03, 08, 13 and 15. Games 02 and 04. | A five-bar gate frames staggered white cottages with clustered chimney pots. The turf ends in fluted chalk beyond the roofs. |
| Cuckmere valley, 0.93 km | Real 05, 07 and 10. Games 01 and 03. | Kayaks paddle along the Cuckmere meanders below the road. Pale rails open a view across the water to the sheep pasture. |
| Chalk brows, 2.55 km | Real 03, 09, 12, 13 and 15. Games 02 and 04. | A kittiwake banks across the green saddles. Flint seams cross the chalk above a milky fringe of surf. |
| Birling Gap, 5.45 km | Real 09, 11 and 12. Games 01 and 04. | The steel stair descends to a grey flint beach. Four cottages stand beside the landing and a blue open-top bus waits inland. |
| Belle Tout, 6.29 km | Real 02, 04, 06 and 14. Games 02 and 05. | A round glass lantern and gallery stand above a flat-roofed lodge. A striped lighthouse marks the water beyond the headland. |
| Return over the downs, 9.61 km | Real 01, 05, 06 and 07. Games 01 and 03. | Wind-shaped trees and chalk tracks lead past the village green and flint houses. The Litlington horse appears above the valley on the descent. |

Cut flutes into the chalk, tint flint bands in the surface and round the turf over the lip. A stepped shingle beach takes the tide beneath the brows. Use foreground gates and hedges for parallax and draw the distant profile as a continuous silhouette on Low. The lighthouse is the squat clifftop Belle Tout shown in real-04, 06 and 14. Cuckmere is a river with cut-off oxbows in a flat floodplain. Use the [coastal study](../../../worlds/sevensisters/README.md#following-the-south-downs) to stage the loop. Keep the bike clear as the view opens over the water. Drive paddle strokes, sheep necks, gull wings and breakers from ride time. Dispose geometry, textures and buffers on exit. Measure the two busiest moving sections as in the performance design and ADRs 0021, 0023, 0030, 0034 and 0035.

## San Francisco Hills (#2208)

The earlier procedural world combines generic city props and a rolling road. Restore the GCN class to the catalogue and use one measured centre line for the camera, grade, vehicles and intersection flats. The 120 m Filbert pitch gains 37.8 m between 2.740 and 2.860 km. Keep railway tracks off the crooked, brick-paved Lombard block.

| Rider view | References | Design |
| --- | --- | --- |
| Russian Hill row houses, 0.10 km | Real 01, 03, 04, 10 and 13. Games 02 and 03. | Painted gables, projecting bays and raised stoops step up the block. Ficus crowns frame the skyline across the lawn. Look for overhead wires, a zebra crossing and a cast manhole. |
| Powell–Hyde line, 1.38 km | Real 02, 07 and 08. Games 02 and 04. | A red-and-cream Powell–Hyde cable car rolls past the signal booth. Its raised clerestory, open platform and running boards sit above steel rails and the narrow grip slot. |
| Filbert wall, 2.82 km | Real 01, 11, 12 and 13. Games 02 and 05. | Stepped sidewalks and handrails follow the 31.5 percent concrete climb. Nose-in cars lean with the slope, wheels turned to the curb. The road levels at the crest. |
| Telegraph Hill crest, 4.22 km | Real 03, 04, 09 and 14. Games 01 and 04. | Red-masked parakeets bank across the fluted shaft and open crown of Coit Tower. Cypress trees rise above the stepped houses of Telegraph Hill. |
| Lombard switchbacks, 6.72 km | Real 05 and 06. Games 03 and 04. | A local car steers through eight red-brick turns. Clipped hedges edge the raised hydrangea beds beneath a blue timbered house. |
| Bay overlook, 8.36 km | Real 02, 07, 11 and 15. Games 01 and 05. | Beyond the foreground wires a red and white ferry trails a widening wake. Marine fog drifts between Alcatraz, the Bay Bridge and the distant hills. |

Follow the grade beneath the cyclist as Filbert rises and levels off. Centre the rider on the tight turns of Lombard Street without cutting through the flower beds. Keep the rear tyre at least 12 px above the route panel and both shoulders clear of the side panels. Reduced motion keeps the approach distance and skips the turns toward landmarks.

Model the bays, dentilled cornices, cable-car roof and Coit Tower’s top openings in silhouette. Borrow the stepped gables of Steiner Street for the fictional opening block. Batch the sloped sidewalks, utility lines and window frames with the scenery. Keep the parakeets in pairs with staggered wingbeats. Place the ferry in front of Alcatraz and taper its wake toward the bow. Keep Alcatraz, the bridge and Telegraph Hill fixed while a translucent layer of fog drifts across the bay. Measure submitted frames with the whole HUD and loaded meshes, and dispose textures, geometry and scene-local actors on exit. See the performance design and ADRs 0021, 0023, 0030, 0034 and 0035.

## Shibuya Crossing (#2209)

The race catalogue selects an 8.15 km course comprising two 4.075 km laps. Use one fixed station, crossing and 109 fork. The geometry determines the grade on Dogenzaka and the HUD elevation. Original nighttime signage uses invented shop names and artwork.

| Rider view | References | Design |
| --- | --- | --- |
| Hachikō station plaza, 0.12 km | Real 02, 11, 13 and 15. Games 03 and 05. | The bronze dog stands on its stone plinth outside the station. Elevated JR tracks cross behind it, below the lit profiles of Hikarie and Scramble Square. |
| Scramble crossing, 0.72 km | Real 02, 03, 08, 13 and 15. Games 01 and 04. | Diagonal and straight zebra stripes meet across one broad junction. Umbrella groups wait together at the curb and then walk several crossings at once. |
| QFRONT screens, 0.81 km | Real 01, 04, 06, 07 and 08. Games 01 and 03. | The curved screen frontage rises above the crossing. Original moving graphics change colour on the panel and glimmer on wet tarmac below. |
| 109 fork, 1.48 km | Real 05, 09, 10 and 12. Games 02 and 03. | The silver cylindrical Shibuya 109 facade stands between the two streets. A taxi passes beneath the green signals and turns onto the climbing road. |
| Dogenzaka climb, 2.65 km | Real 03, 09, 10 and 12. Games 01, 02 and 05. | Vertical karaoke and hotel signs stack above narrow shopfronts. Clear umbrellas catch the colour of individual signs as riders climb Dogenzaka. |
| Station return, 4.79 km | Real 04, 06, 07, 11 and 14. Games 03 and 04. | A second pass brings the screen, waiting pedestrians and elevated train into a single street-level view. The tower lights remain visible above the train. |

Use the [six matched views and photographic notes](../../../worlds/shibuya/scenery/README.md) for the spring evening treatment. Keep the viaduct's cream fascia and dark cross-bracing legible behind Hachikō. Four perimeter zebras and the broader diagonal share rounded waiting areas with ribbed umbrella silhouettes. The QFRONT mullions continue in front of the stacked display. Carry its changing light into the wet lane. Keep the 109 drum silver and gridded, and set its entrance against the passing cab's illuminated roof and rotating wheels. A vermilion gateway, backlit lanterns and shop curtains break the climb into short blocks.

Drive the umbrella height from the gait, wheel rotation from distance traveled, reflected light from the screen clock and the suspended lanterns from a small pendulum swing. Check moving, held and resumed poses through the normal ride probe along with preview framing and a cached finish.

Bake window and shop lighting into shared facade atlases. Draw the near wet-asphalt reflection in the same colours as the screen above it. One pedestrian cycle holds the umbrella groups on both corners and starts the diagonal and straight crossings together. Keep the rider lane clear. The train follows the viaduct, and the taxi follows the road. Batch repeated street and window geometry by block and retain the distinctive silhouettes on Low. Dispose the scene and its materials on exit. Use the performance design and ADRs 0021, 0023, 0030, 0034 and 0035 for the submitted-frame checks.

## Silverstone Track Day (#2210)

Late afternoon sun warms the pit walls below a bank of soft cloud. A narrower grain on the damp asphalt keeps the grid marks legible at cycling speed. The race catalogue loads a fixed native course through the course registry. Compress the circuit to two equal 5.544 km laps to retain the 11.0875 km class progression. Orient the projecting roof, garage apron and stands beside the racing surface, with painted kerbs following the actual apex and gravel outside each turn. Check hedge placement against the entire circuit so the way back through the infield stays clear. The original photographs and game references are present with their credits in docs/worlds/silverstone on the default branch.

| Rider view | References | Design |
| --- | --- | --- |
| Hamilton Straight and the Wing, 0.10 km | Real 01–03 and 09. Games 02 and 04. | Three cyclists warm up on trainers beside the striped pit apron. Numbered bays and a chequered podium sit under the Wing’s folded roof. A glass walkway crosses the grid to the hotel. |
| BRDC clubhouse, 1.42 km | Real 04, 06 and 07. Games 01 and 03. | A crew member pushes a trolley of slick tyres past two curved glass terraces. White sails stretch between the masts and a flag streams beside the terrace. |
| Maggotts and Becketts, 3.18 km | Real 05, 07, 08 and 13. Games 03 and 05. | Staggered timber suites overlook the red and white kerbs. The rubbered line changes sides beneath a blue grandstand. Flags stream behind the fence. |
| Hangar Straight, 4.15 km | Real 08, 11 and 13. Games 01 and 02. | The straight passes under a green bridge between mown banks. Coloured boards and a line of flags carry the eye toward Stowe. |
| Stowe gravel trap, 4.85 km | Real 10–15. Games 03 and 05. | A winged coupé tracks the bend beside the bike. Its front wheels steer and its tail lamps brighten. Gravel, open bleachers and a line of bell tents lead toward Vale. |
| Club and the pit entrance, 5.48 km | Real 01, 04, 07 and 09. Games 02 and 04. | A marshal in orange waves a chequered flag beside the pit wall. Grid boxes, the signal bridge and the Wing lead riders into the next lap. |

The asphalt carries the worn rubber line and edge paint. Batch fence posts, seat rows and garage doors into local native sections. Draw the Wing’s folded roof and long grandstand silhouettes from further away than the gravel and wire mesh. Sample track-day car, trolley and marshal poses on ride time and release the geometry and materials on route exit. Verify Low/WebGL 2 from map selection, followed by separate 60-second performance samples through Hamilton Straight and the esses (ADRs 0021, 0023, 0030, 0034 and 0035).

Use the course’s existing Blender rider kit and shared pedal batch for three stationary bikes on the service side of the straight. Pose each at its own cadence before batching. A fixed roller and axle supports hold each rear wheel. Keep the warm-up separate from the race standings and outside the eight-metre half width. Repeat the same installation on lap two and keep the camera and poses still relative to the road when reduced motion is on. The helmet and bike move together, following the baked turn from ADR 0036. Release each rider’s materials and skeleton on course exit.

The flight of garage doors follows the grade into Club. Recess the podium into the silver roof, add a red lip to the upper gallery and carry a glass truss across the road to the hotel balconies. Use the timing line, staggered grid boxes and five banks of lights to frame Hamilton Straight. Shorten both buildings to fit the class and omit advertising.

Build the BRDC clubhouse as a shallow curve. Use eight independent peaks in the canvas roof, two viewing galleries and a flag mast in front of the terraces. Centre the moving trolley on the paved service strip with clear space on either side. Turn the wheels through the distance rolled divided by the tyre radius. Offset the balconies of the timber suites along the approach to Becketts. On Hangar Straight distinguish the opaque green bridge and its wide banking from the glass truss on the pit straight. Group each line of flags into a single piece of cloth geometry, pinned along each mast. Let the free edges follow a travelling wave on ride time. Keep both stands and bridge legible on Low.

Follow a winged coupé through the Stowe turn on both laps. Turn the front axle toward the next few metres of road and derive wheel rotation from the distance rolled. Keep the car to the left of the cyclist, below the open seating bank. Place a gravel trap and red and white kerbs at the road edge, brake boards before the turn and rows of canvas tents beyond the fence. The two Low previews show the Wing and Club approaches. Check the full-size High and Low views at matching ride times, with the bike’s contact point in frame.

## Isle of Skye Fog (#2211)

Retain the muted light and moist single-track road of the existing world palette. The rider enters via the catalogue and the course registry loads the original 12.725 km course with the GCN class. Use distinct relief for the dark gabbro ridge and the rounded rusty hills. Ground the pools, bridges, houses and animals against the measured road.

| Rider view | References | Design |
| --- | --- | --- |
| Carbost crofts, 0.10 km | Real 02, 03 and 14. Games 01 and 02. | The shore road squeezes between a white distillery warehouse and the rail. Ahead, the inn, coffee cabin and slate roofs give way to a white church with paired round windows. |
| Loch Harport, 1.78 km | Real 03, 12 and 14. Games 01 and 05. | A timber pier reaches into the loch. A saltire moves over a two-masted sailing ship. Yachts line up at yellow moorings below a continuous, inhabited hillside. |
| Red Cuillin shoulder, 3.98 km | Real 06, 11 and 15. Games 03 and 05. | A Highland cow grazes near a white diamond and a field gate. Rough wire fences rise and dip over the heather below the rounded russet summits. |
| Fairy Pools burn, 6.32 km | Real 04, 05 and 07. Games 03 and 04. | The trail marker stands beside a sinuous gravel path. White cascades plunge between dark ledges into a green pool on the right. A sharp cleft splits the mountain above them. |
| Black Cuillin mist, 8.84 km | Real 01, 05, 08, 09 and 13. Games 02 and 04. | Pale threads of cloud cut across the dark peaks above a belt of conifers. A small flock grazes near the passing place in front of the ridge. |
| Glen Brittle shore, 12.14 km | Real 01, 04, 10 and 11. Games 01 and 05. | Beyond the burn and hostel, the road skirts black sand and turns past the green campsite café with a red telephone kiosk. Pale breakers pick out the edge of the bay. |

Follow the [photo study](../../../worlds/skye/README.md#following-the-glen-brittle-road). Join both lochs to sloping banks. Fold the corries into the hillside and vary cloud opacity with altitude. Drive the ship flag with the ride clock and freeze it on pause. The ridge is fixed beyond the travelling bike. Place low moving fog in the glen between rider and peaks, keeping nearby signs and the HUD clear. A separate water surface carries the falls over the lip of the rock cut. Keep the two lochs in their own valleys. Batch bracken, stones and roadside clumps, use one reusable rig for grazing cattle, and release the glen materials and moving groups on exit. Use the budgets and backends in ADRs 0021, 0023, 0030, 0034 and 0035.

## Songkran, Bangkok (#2212)

The four-lap race uses one original 2.9375 km district loop to cover the full 11.75 km GCN class. Retain the original street palette and soaked surface. The catalogue and course registry load the scene only on entering the race. The existing credited photographs and game plates are complete in docs/worlds/songkran on the default branch. Silom crowd photos establish density and Chiang Mai photos inform the bucket and water-toy poses. The Thai temple photograph informs roof materials and decoration.

| Rider view | References | Design |
| --- | --- | --- |
| Khao San shopfronts, 0.10 km | Real 05, 07, 08 and 10. Games 01 and 05. | The blue Thanon Khao San plate and a white distance marker flank a festival truss. Above the soaked granite, banners sway over a clear riding lane between hostel signs and awnings. |
| Songkran water fight, 0.48 km | Real 01–04, 06, 11 and 13. Games 01 and 04. | Bright drops break away from a water arc between blue refill drums and the lane. A bucket tips beside festivalgoers in floral shirts with white chalk paste on their cheeks. |
| Pad thai and fruit carts, 0.96 km | Real 07–10 and 14. Games 02 and 03. | Steam rises from a dark wok. Shaded pushcarts carry stacks of mangoes and bottles behind small menu boards. Light catches the metal rails and spoked wheels. |
| Tuk-tuk rank, 1.42 km | Real 02, 08, 10 and 14. Games 03 and 05. | A three-wheel taxi rolls past the rank. Other tuk-tuks face the rider with three round lamps, colored seats, arched canopies and polished passenger rails. |
| Wat Chana Songkhram approach, 2.34 km | Real 07–10 and 15. Games 02 and 04. | The maroon and gold nameplate marks Wat Chana Songkhram. White chedis and a bell tower rise beside the red tiled gables above a walled courtyard. |
| Evening on Khao San, 9.31 km | Real 05, 06, 09, 11–13. Games 01 and 05. | On the last lap, colored lamps chase across the truss. Thai signs and warm bulbs shine above the spray and cast broken bands of color onto wet granite. |

Read the [Bangkok photo notes](../../../worlds/songkran/SOURCES.md#khao-san-street-study) alongside the original references. Match the handedness of each shophouse to the side of the road. Repeat signs and stalls in small clusters with open sight lines between them. Keep the brightest reflected strips near the gutters to preserve contrast behind the rider. Batch the static art and street fronts by block. The ride clock drives banners, water, taxi wheels, steam and festival lamps. Reduced motion holds them still while distance sets the transition to evening. Loading remains local to this course. Dispose of course textures, merged vehicle geometry and water meshes on exit (ADRs 0021, 0023, 0030, 0034 and 0035).

## South Beach Sunrise (#2213)

[Views and photographic references](../../../worlds/southbeach/scenery/README.md) follow the six mock distances. This is a compressed ride through South Beach. The GCN grade, street order and closing vista are specific to the game.

**Street and shoreline.** Keep the rider on the same two-way asphalt, with a rose park path on the east and a yellow café curb on the west. Cut window bays from the local hotel sheet for the side and background buildings. Reserve each named elevation for its own block, with a projecting double-faced sign at the Colony and Breakwater and three rounded fluted piers at the Carlyle. Use round whitewall wheels, chrome bumpers, canvas shades, planters and separate chair seats. Vary the skyline with recessed alleys, projecting brows and a stepped, finned tower between contrasting balcony wings at the line. Place a run of exhibition panels on the grass and build the actual huts on skids with cross braces, rails and stairs facing the ocean. Leave space in the palms and dune planting for the sunlit horizon. Sample the local Atlantic image across the open sky without changing the course profile.

**Two motion checks.** First follow the sign and pier lights from the street, then the pennant at the beach. Expose the live light opacity and cloth deflection to the ride probe. Keep the glow local to the signs, and hold the attachment edge of the cloth to the pole. In the second pass keep the people over paving. Ground the cleaner’s broom at the terrace. Give the skater a supporting leg and a free skate that comes back under the hip, with elbow swing for balance. Connect the hand and dog collar with a dipped lead. Alternate the dog’s diagonal pairs as the walker steps. Sample the ankle, wrist and paw positions on ride time, freeze them on pause and bound all movement to these short sections. Use the same Low and High course geometry for the named views, with individual gallery and street props baked into the scenery. Release all per-ride resources on exit.

The current Race selector maps South Beach to the Vice City GLB because Vice City shares its World Ride palette. Distinguish the requested catalogue world when selecting a native asset, keeping Vice City’s independent race and class preparation intact. South Beach loads its own 7.025 km Ocean Drive. Keep the pastel hotels, Caribbean colours, open Atlantic, painted road writing and closing deco tower praised in rider feedback #898 and documented in the earlier bend captures. The course derives the grade of each stage from its resistance.

| Rider view | References | Design |
| --- | --- | --- |
| Colony Hotel, 0.10 km | Real 01, 04, 07 and 09. Games 01 and 03. | The vertical COLONY fin glows blue above white horizontal eyebrows. The first palms cast long shadows across the café frontage and painted race lane. |
| Carlyle café terrace, 1.34 km | Real 02, 03 and 08. Games 01 and 02. | The Carlyle’s stepped mint frontage rises behind striped umbrellas, menu stands and a parked two-tone convertible. A cleaner sweeps the sidewalk. |
| Breakwater neon fin, 2.64 km | Real 04, 06, 07 and 09. Games 02 and 03. | The central stepped fin reads BREAKWATER above the coral and cream wings. Its neon fades as the sun climbs; the original sprint paint follows the uphill grade. |
| Lummus Park beachwalk, 4.01 km | Real 05, 10, 14 and 15. Games 01, 04 and 05. | A rollerblader and a dog walker pass under slender royal palms beside the paved beachwalk. Sea oats and the Atlantic show through the gaps. |
| Lifeguard stand at sunrise, 5.15 km | Real 11–15. Games 03–05. | A turquoise and pink raised tower, stairs and railings stand on the open sand. The low orange sun and a narrow band of reflected light sit over the sea. |
| Ocean Drive finish tower, 6.82 km | Real 01–03, 06 and 09. Games 01 and 03. | The stepped art deco crown stands on the final sightline. A long boulevard of pastel hotels, café terraces and palms leads to the finish. |

Model the projecting brows, stepped hotel fins and station platforms. Bake palm shadows along the actual grade. Use original hotel elevations and a common foliage atlas, separate the beachwalk from the road, and keep the sea visible on Low. Animate neon, cleaner and rollerblader on ride time. Release their geometry, textures and lighting when leaving the race. Use ADRs 0021, 0023, 0030, 0034 and 0035 and the performance design for the two one-minute measurements.

## Calgary Stampede (#2214)

Keep the thirteen-stage GCN class and use its resistance changes for the grade. Calgary Tower and the Rockies are fixed distant landmarks. Split the street, oval and park scenery into distance-culled sections. The game references guide the view over the cyclist and the photos guide the proportions, colours and spacing.

| Rider view | References | Design |
| --- | --- | --- |
| Downtown parade, 0.12 km | Real 01–05 and 15. Games 01 and 03. | A line of white-hatted musicians in red plays under the Calgary Tower. A mallet strikes a bass drum beside the brass section. Sandstone arches, red flags and a glazed Plus 15 walkway frame the avenue. |
| Parade float, 2.23 km | Real 01–05 and 10. Games 01 and 02. | A white cowboy hat with an upturned brim and red band tips to the spectators from a moving, gold-trimmed wagon. Rails and bleachers separate the float from the crowd. |
| Chuckwagon track, 4.54 km | Real 06, 07 and 13. Games 02 and 05. | Two pairs of horses in bright blue harness pull the driver and a blue and cream covered wagon along the dirt track. A white rail separates the angled turn from the rider. |
| Grandstand and chutes, 6.91 km | Real 08, 09, 13 and 14. Games 01 and 04. | Mounted flag bearers in red pass white numbered chutes below a scalloped roof. A glass clubhouse separates the shadowed upper seats from the sunlit crowd. |
| Elbow River Camp, 9.12 km | See the park and bridge references in the course notes. Games 03 and 05. | Ripples pass beneath the dark steel arch of Weadick Crossing. A grassy circle of 26 plain canvas tipis stands across the water, with a paved path, trees and skyline beyond. |
| Stampede Park midway, 12.65 km | Real 10–13 and 15. Games 01 and 04. | Turquoise two-seat chairs pass above the food stalls as the wheel turns with twenty upright gondolas. The curved Saddledome roof rises behind the midway. |

Batch distant hats, railings and canopy supports; keep the four articulated horses and their wagon near the rider. Advance their legs, the float axle and the wheel on ride time. Bake dirt ruts, storefront wear and recessed shadows into the low-tier surfaces. Release section buffers, atlas textures and moving assemblies on exit. Compare six matching rider captures and measure one minute at each tablet station. See ADRs 0021, 0023, 0030, 0034 and 0035.

Build the sandstone hotel frontage, steel and glass walkways, tower and stepped viewing areas in Blender. Reserve western shopfronts for the approach to the park. In the race, batch each instrument row separately from its moving mallets. Turn the hat on its own pivot over a rolling flatbed, leaving the cycle lane open. Follow the local grade through both views.

Give the horses a four-beat stride with separate foreleg and hock motion. Put the two wheel horses behind the leaders. Keep the wagon beside the rider during the camera turn. Face the stands across a separate patch of dirt, leaving sightlines to the glass clubhouse and a moving row of mounted flags. Keep repeated details in batches.

Place the camp across the Elbow River. Use the bridge survey proportions for its through arch. Keep the view on the public path, with canvas and lodge poles in a circle around the common lawn. Leave family paintings out. At the midway, keep the twenty gondolas upright as the rim turns. Move turquoise chairs in opposite directions on paired cables above head height. The two catalogue views use the opening band and the midway with an orange jersey.

## Stanley Park Seawall (#2215)

Preserve the earlier graded pavement lettering, sea to the right and sequence of landmarks from feedback #910. Use the 15-minute class to define the 6.2 km ride and its changes of grade. Keep the North Shore, offshore rocks and bridge fixed in world space.

| Rider view | References | Design |
| --- | --- | --- |
| Seawall cycle path, 0.10 km | Real 01, 03 and 14. Games 01 and 04. | A white line and bicycle markings follow the camber of the narrow path above coursed stone. The footpath and dark tidal rocks face open water on the right, with cedars inland. |
| Brockton Point poles, 1.09 km | Real 07 and 08. Games 01 and 04. | A break in the cedar wall reveals tall painted wooden poles of different heights in the clearing. Visitors gather on the path below the broad wings. |
| Brockton Point light, 2.04 km | Real 01, 02 and 10. Games 01 and 05. | The squat white lighthouse has a broad red band and lantern on its headland. A sailor trims the boom on a boat just off the seawall. |
| Burrard Inlet, 3.22 km | Real 04–06, 10 and 11. Games 02 and 03. | A freighter moves across cool blue water in front of successive forested North Shore ridges. Kelp, tide pools and wet stones mark the waterline. |
| Siwash Rock, 4.48 km | Real 03, 09, 12 and 14. Games 01 and 05. | A solitary tree leans over a weathered sea stack with a narrow base amid surf and boulders. Waves rise and fall below the basalt cliff on the other side of the path. |
| Lions Gate Bridge, 5.91 km | Real 02, 04–06, 10, 11, 13 and 15. Games 02, 03 and 05. | The green lattice suspension towers, stiffening truss and vertical hangers grow over the rider on the closing sprint; mountains show through the open steelwork. |

Use a low coastal sun over cool water. Use two moving wave samples to distort a single half-resolution reflection above Low detail. Low keeps animated highlights and skips the extra pass. Keep the chase camera over the five-metre path as it turns toward each landmark. Model ferns, flowering ground cover and cedar trunks beside the shaded path. Seat Brockton Light on a rocky headland and light the lantern and bridge. Shape the hulls, rigging, sails and freight stacks in batches that move with the existing boat and freighter.

Give the suspension deck depth, carry its cable down to the anchored ends and brace both tower legs. Use paired crossed cutouts for the red cedars and original cliff surface artwork. Batch rocks and rough stone coping in culled road sections. Update the boom, ship and tidal wash from ride time and release all textures, meshes and animation state on exit. Retain the existing bend comparison alongside six matched views. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Great St Bernard Pass (#2216)

Keep the grade tied to the GCN climbing efforts. Above the gallery the route turns back across the valley and then enters the rocky saddle around the lake. Place the hospice, customs and statue on the same summit approach so they grow in the view as the rider climbs. Use the [additional photographs](../../../worlds/stbernard/README.md#riding-up-from-valais) for the road furniture, shore and buildings. Preserve the order of the workout scenes and keep the ice below the road edge.

| Rider view | References | Design |
| --- | --- | --- |
| Avalanche gallery, 0.12 km | Real 01, 04 and 06. Games 01 and 03. | Spaced ribs cast bands of shade over the road. Behind the columns, a broken rock face catches the light on the left and the blue solar pontoons of Lac des Toules appear through double rails on the right. |
| Granite switchbacks, 4.12 km | Real 01, 03–06, 13 and 15. Games 02 and 05. | The road wraps around a dry stone wall under fractured crags. Black bands pick out the white posts along the outer rail and the next traverse cuts across green alpine pasture. |
| Snow cutting, 8.24 km | Real 02, 04 and 14. Games 01–04. | A narrow blue line of meltwater follows the toe of the snow cutting. A stepped bank on one side and a lower broken shelf on the other reveal the skyline between them. |
| Summit lake, 12.75 km | Real 08, 09, 12 and 14. Games 01 and 05. | Dark water ripples around the cross on its small island. Thick sheets of ice catch the light in front of the hotel and the gabled market stalls on the far shore. |
| Hospice and kennels, 15.51 km | Real 07, 09 and 11. Games 01 and 03. | The hospice and inn meet above the road in a covered footbridge. A Swiss flag moves beside the court and a Saint Bernard turns its head at the entrance to three copper-coloured kennel bays. |
| Swiss–Italian border, 17.09 km | Real 07, 10 and 11. Games 02 and 04. | A blue pass sign, an engraved boundary stone and a grey customs house flank the road into Italy. Wind catches the two flags below a bronze figure pointing back towards the hospice. |

Build the gallery beams along the grade and project bands of light across the lane. Keep the skyline fixed in world space and vary the folds of rock in front of it. Cap the gables under ribbed copper roofs. Given a rider beside the kennel, when they pause, the head and the courtyard flag both hold their poses. On resume the head turns and the flag waves again. Drive these, the water and the border flags from the same ride clock. Release the scene resources on exit. Compare six matched rider captures and measure actual submissions through the gallery and hospice. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Stelvio Pass (#2217)

The original scene paints the wall of hairpins and fixes its horizon as the rider turns. Preserve that stable skyline and the grade-aligned props from the previous bend review. Compress the 48 numbered bends into the GCN class distance. The native road itself doubles back across a shared hillside. The profile reaches 2,757 m on the final stage. Real 03 depicts the Sustenpass, and supplies retaining-wall proportions only.

| Rider view | References | Design |
| --- | --- | --- |
| Trafoi larches, 0.10 km | Real 01, 02 and 15. Games 04 and 05. | The dark spire and clock at Trafoi rise over the red shutters and moving flag of the Bella Vista. A rider pedals between flowering shrubs, pines and the first white numbered sign. |
| Stone retaining wall, 1.57 km | Real 01–03, 06 and 12. Games 02 and 05. | A motorbike leans past a tall stone cut and a low downhill parapet. Bright stone caps, white edges and sunlit larches separate the traverses. |
| Trafoi wall of hairpins, 3.83 km | Real 04, 05, 07–09, 12 and 13. Games 02–04. | The rider rounds a numbered bend above Franzenshöhe. Open meadow reveals the ascending ribbons of asphalt and their stone supports. |
| Painted climbers’ bend, 5.21 km | Real 01, 05 and 14. Games 03 and 05. | Broad uphill lettering and tricolour stripes point past a cream camper with a rear carrier. Supporters line the outside of the hairpin. |
| Ortler snowfield, 6.73 km | Real 02, 06–08 and 14. Games 01–04. | Giro fans wave a tricolour beside a rough snowbank. The Ortler glacier rises beyond a slope of broken scree and narrow ledges. |
| Passo dello Stelvio summit, 8.05 km | Real 10, 11 and 14. Games 01 and 05. | At turn one the Trincerone cable car crosses behind the summit hotel, souvenir shop and orange grill. A bilingual sign marks the 2,757 m pass. |

Given a rider on the lower approach, the high snow traverse or the finish, when the ride clock advances, the hotel flag, a supporter’s tricolour and the Trincerone cabin move in their respective scenes. Pause freezes each pose and resume continues from there. Keep the poles and paired ropes fixed in course space. See [field references](../../../worlds/stelvio/SOURCES.md).

Set the station and number of each physical turn from the same course geometry used by its sign. Fit the ground between adjacent traverses. Keep the Ortler massif fixed and use distance-limited sections for wall stones, larches, lettering and stalls. Animate the fellow rider, motorbike and camper on ride time. Dispose their meshes and shared material maps on exit. Retain the historical captures alongside six matched rider views, with one-minute measurements in the forest and at the upper wall. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Mongolian Steppe (#2218)

Use the original eighteen class stages to place the rises and hollows of the grass track. The distant rolling ridge stays fixed in world space while nearby wheel ruts split and rejoin. The five game references guide the size of nearby objects and the space above the rider; the credited photos guide the landscape and architecture.

| Rider view | References | Design |
| --- | --- | --- |
| Branching double-track, 0.12 km | Real 01–04. Games 01 and 03. | Two sunken wheel marks curve through short grass and an older pair peels away across the plain. Cloud shadows stretch over the rolling hills beyond the split. |
| Ger camp, 3.16 km | Real 05, 06 and 14. Games 02 and 05. | White felt gers have painted orange doors, blue trim and dark ropes. Smoke curls downwind from the nearest stovepipe above the camp. |
| Running horses, 6.55 km | Real 09, 10 and 15. Games 01 and 03. | Dun and chestnut horses lift their hooves in a staggered gallop. Dark manes and tails stand out above puffs of dust beside the track. |
| Ovoo cairn, 9.74 km | Real 07, 08 and 13. Games 01 and 04. | Blue khadag scarves stream from the narrow crown of poles above a mound of broken stone. Tied fabric hangs in folds below the moving tips. |
| Herders and livestock, 13.42 km | Real 09–13. Games 02 and 05. | A mounted herder wears a blue deel and a warm sash. Horned goats and shaggy yaks graze among pale sheep at the flowered verge. |
| Evening grassland, 18.74 km | Real 03, 05, 13–15. Games 01 and 05. | A low sun catches the warm grass beyond grazing horses and a pair of gers. Long shadows stretch towards the rider under the cool upper sky. |

Map the cloud panorama around the viewer with an unbroken horizon and enough vertical coverage for the whole chase view. Ease each turn back towards the road as its target comes alongside. Keep the foreground grass short, let older ruts narrow as they meet and hold the distant ridges fixed in world space.

Use the track grade for the ger platforms and livestock. Render nearby animals as a bounded batch. Tie smoke, gait, grazing heads, scarf folds and cloud shadows to ride time. Release buffers, geometry and textures on exit. Compare the six [rider views and field references](../../../worlds/steppe/scenery/README.md) and measure submitted frames at the opening and beside the moving horses. See ADRs 0021, 0023, 0030, 0034 and 0035.

## St. Patrick’s Day, Dublin (#2219)

Stretch the parade itinerary to the original class distance. Keep the Spire in world space and preserve the relative scale of the GPO, the median and the river. As in Caribana, the near parade articulates while recessed stone and glass establish mid-distance depth.

| Rider view | References | Design |
| --- | --- | --- |
| Luas median, 0.12 km | Real 06, 07 and 09. Games 01 and 04. | Large green shamrock flags and tricolours rise above packed barriers beside the Luas tracks. A granite island, open-branched trees and saucer lamps break up the wet boulevard. |
| The Spire, 2.18 km | Real 07, 09 and 15. Games 02 and 05. | The lower ten metres of the Spire pick up fragments of street colour above a bronze spiral. Pale steel tapers out of the frame between the avenue’s lamps. |
| General Post Office, 4.29 km | Real 06, 08 and 10. Games 03 and 05. | The camera turns towards the six pale Ionic columns, their decorated frieze, gable and roof figures. Across the tracks a gold clock projects from Clerys’ iron windows. |
| Pipe band, 6.58 km | Real 01, 02, 04 and 05. Games 01 and 03. | A scarlet sash, red drums and blue tartan pick out a moving line of pipers and drummers. Black drones with pale mounts rise above the shoulders beside a packed grandstand. |
| Parade puppet, 8.71 km | Real 03, 11, 12 and 14. Games 01 and 04. | A large river salmon nods above a wheeled parade cart. Scaled green flanks, orange fins, gold trim and bright parasols lift the pageant above the railings. |
| O’Connell Bridge, 11.79 km | Real 09, 10, 13 and 15. Games 02 and 05. | Beyond the O’Connell Monument, three-light standards flank the stone balustrade. A red launch sits on the Liffey below the pale arch of the Ha’penny Bridge. |

Model six Ionic columns, a tapered steel Spire, bridge piers and the bronze monument. Batch the static crowd and animate bounded near figures on the ride clock. Wet stone uses baked highlights and dark recesses. Scale curb and track height to the class grade. Capture the six rider views and measure the opening and pipe band on the simulated tablet. Dispose of route textures, figures and instance buffers on exit. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Strade Bianche (#2220)

The class fixes the grade and the 8.25 km length. The course compresses the gravel sectors and Siena approach into that distance. The two separate skyline landmarks stay anchored as the road turns. Keep the shadowed cypress avenue in the middle distance and the ruts, riders and fans nearest the rider.

| Rider view | References | Design |
| --- | --- | --- |
| White gravel sector, 0.12 km | Real 01, 02 and 05. Games 01 and 02. | A peaked stone and claret sector markers flank pale wheel lines. Loose dark gravel breaks into tufts of grass at the shoulders. |
| Cypress avenue, 1.54 km | Real 02, 04, 05 and 09. Games 03 and 04. | Pencil cypresses cast long shadows over a curving farm drive. Stone gateposts, stepped terracotta roofs and an olive grove sit above the road. |
| Crete Senesi, 3.10 km | Real 03, 07, 10 and 11. Games 03 and 04. | Ribbed cuts of pale clay emerge from spring crops. The field boundaries bend with the slope and bushes cluster along the gullies. |
| Dust behind the bunch, 4.59 km | Real 01, 05 and 06. Games 01 and 02. | Riders turn their cranks under a line of utility poles. White dust lifts off their tyres, drifts to the verge and thins out. |
| Tifosi on the gravel bank, 6.37 km | Real 01, 08 and 15. Games 01 and 05. | Spectators stand on the stone bank at Le Tolfe. A tricolour waves above the claret barriers near the numbered arch and a raised viewing terrace. |
| Piazza del Campo, 8.05 km | Real 12–15. Games 03 and 05. | A grey stone course leads into the nine wedges of the Campo. The clock tower and open chapel stand to the left of the finish, with the striped bell tower and dome across the square. |

Follow the [rider photo guide](../../../worlds/strade/README.md#checking-the-ride-against-photographs). Carry the stone road under the two arches of the Fontebranda gate. Let shutters and lanterns frame the descent before the piazza opens up. Place the timing line on the grey outer paving, with the brick fan to its right. Stop the rural planting before the first city wall.

Build the Torre del Mangia with its brick shaft, projecting pale crown and bell opening. Give the Duomo its striped campanile and separate dome. Merge repeated cypresses, roof geometry and sector signs. Animate a bounded number of riders, fans and translucent dust patches on ride time. Release shared textures, geometry and instance buffers on exit. Capture the six rider views and measure the opening and dust sections on the simulated tablet. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Strasbourg Christmas Market (#2221)

Extend the market itinerary to the original 10.15 km class distance. Keep the cathedral’s single spire fixed above the lanes, open the square around the Christmas tree, and lower the river below the quays. Full-height shop fronts read at rider scale, while rooflines and the distant towers sit behind the chalets.

| Rider view | References | Design |
| --- | --- | --- |
| Garland lane, 0.12 km | Real 01, 02, 07 and 09. Games 01, 03 and 04. | The Porte des Lumières spans the damp cobbles. Golden stars, two bright bears and a fan of white rays frame the red light curtains beyond. |
| Cathedral square, 1.83 km | Real 03, 06, 08 and 12. Games 01 and 03. | A single sandstone spire rises above the amber rose window. A two-tier carousel with pale horses and a scalloped crown lights the opposite side of the square. |
| Market chalets, 3.57 km | Real 03, 04, 07, 10 and 11. Games 02 and 05. | Steam rises from copper pots on the left. Striped light canes and hanging baubles mark the entrance to the Christkindelsmärik. |
| Rue Mercière, 5.32 km | Real 01, 08, 09 and 15. Games 01 and 02. | Five blue and gold trumpet angels alternate over the lane. Bears and wrapped gifts perch on projecting timber bays. |
| Place Kléber, 7.21 km | Real 05, 10 and 13. Games 03 and 05. | A star crowns the Grand Sapin above red ornaments and a village of lantern houses. A sandstone arcade frames the square. |
| Ponts Couverts, 9.87 km | Real 09 and 14. Games 04 and 05. | Violet arches span the Ill between brick towers. The quay lanterns and golden embankments cast broken reflections over the dark water. |

Break warm highlights over individual paving stones. Compress the market into a single lane, drawing on decorations from several winters. See the [photographic references](../../../worlds/strasbourg/SOURCES.md). Share materials across repeated roof timbers, market roofs and overhead lights. Vary the lanes between landmarks with ice-blue stars and three-tier chandeliers. Tie the steam from the copper pots, tree bulbs and rippling canal highlights to the ride clock. Bound translucent layers and release their textures and geometry on exit. Capture six rider views and measure the opening and Place Kléber on the simulated tablet. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Suburban Sunrise (#2222)

The register of the street changes from a straight tree tunnel to gently curved residential blocks and a broad cul-de-sac. Use the Quebec, Connecticut and Wisconsin imagery for maple and porch proportions. It is a composite residential avenue. Class resistance supplies the grade across the original 6.575 km distance.

| Rider view | References | Design |
| --- | --- | --- |
| Maple canopy, 0.12 km | Real 01–04 and 10. Games 01 and 04. | At dawn, gold maple branches arch over the rider and cast long broken shadows. Paired globe lamps and parked family cars frame the street. |
| Porch row, 1.19 km | Real 05–08 and 12. Games 02 and 03. | A dormer crowns a two-storey home. Warm windowpanes, porch rails, painted columns and flowerpots face the sidewalk. |
| Lawn sprinklers, 2.46 km | Real 04, 07, 13 and 14. Games 01 and 03. | Bright jets fan out from a hose-fed sprinkler and break into drops over the lawn beside the sidewalk. |
| Newspaper delivery, 3.73 km | Real 01, 03, 06 and 12. Games 02 and 04. | A courier with a cream canvas bag cycles past the mailboxes. A rolled paper with a red band arcs toward a front walk. |
| The waking block, 4.91 km | Real 05, 08, 11 and 12. Games 03 and 05. | A neighbour in blue waves from the porch with a mug in hand. A jogger passes a dog walker holding a red leash. |
| Cul-de-sac loop, 6.35 km | Real 08–10, 14 and 15. Games 01 and 05. | The road curves around a green with an octagonal bandstand. Cream crossed rails stand out against the teal woodwork. |

Keep distant trees stationary behind the near maple branches and the delivery cyclist. Cast long dawn shadows along the road and grass strips. Set porch steps, driveways and moving actors on the course grade. Share geometry for cars and street furniture and bound the moving water droplets and paper. Dispose of their meshes and textures on exit. Capture six rider views and measure the opening and delivery scenes. See ADRs 0021, 0023, 0030, 0034 and 0035.

[Ontario reference photos and visual decisions](../../../worlds/suburbia/README.md) supplement the original sources. Keep the neighbourhood fictional.

1. Given a rider on Low, when Maple Avenue opens, reaches the porch row and rounds the green, then the crowns close above the rider, lit panes show between porch posts and the teal skirt and crossed rails identify the bandstand. Keep the branch shadows on the pavement. Keep trunks and parked cars outside the riding line.
2. Given a moving ride, when the rider passes the sprinkler, delivery and porch, then the spray breaks into drops, the banded paper leaves a visible canvas bag and the dog steps with its walker. Pause freezes the poses. Resume restarts them. Home, Map Select and Race Setup show the same avenue and framed rider when online and cached.

## Surfers Paradise (#2223)

Extend the beachfront itinerary and its inland tram section to the 13.2 km class distance. Keep Q1 fixed behind the moving foreground and leave the wide ocean visible between palms. The photos establish building profiles, reflective beach width and tram livery. The game views establish the clearance around the cyclist and the legibility of the next landmark.

| Rider view | References | Design |
| --- | --- | --- |
| The Esplanade, 0.12 km | Real 01, 04, 09 and 12. Games 01 and 03. | Curved banner lights and shaded shop windows line the apartment side of the Esplanade. A clear marked lane separates parked cars from a foreshore of timber loungers, silver rails and palms. |
| Q1 above the foreshore, 2.23 km | Real 03, 05, 06 and 07. Games 01 and 03. | Q1 rises above low shop awnings. White bands wrap the blue glass, a dark observation deck sits beneath the open steel sail and an offset mast catches the sun. |
| Breakers and surfers, 4.42 km | Real 07 and 09–12. Games 02 and 04. | Silver gulls and a row of blue surf-school boards lead down the sand to paddlers and surfers. Broken crests advance across turquoise swells into a bright line of foam over wet sand. |
| Cavill Avenue arch, 6.63 km | Real 01, 02 and 04. Games 01 and 05. | Curved steel fins on dark plinths frame the Pacific beyond the Surfers Paradise lettering. Green-striped parasols shade white picnic tables beside a blue and gold wave pattern and a beach access ramp. |
| Patrolled beach, 9.05 km | Real 05, 07, 09 and 13. Games 04 and 05. | Two red and yellow flags flank the yellow cabin of Tower 34. The lookout stands on cross-braced legs above a beach notice, a rescue buggy and its roof-mounted board. |
| Cavill Avenue station, 12.88 km | Real 08, 14 and 15. Games 01 and 03. | A yellow seven-section tram with dark cab glass, flexible joints and a pantograph passes a folded orange station canopy. A raised tactile edge and rails set into concrete separate the platform from the road. |

Merge repeated tower floors and palms, with taller skyline forms visible beyond the street. Model Q1’s wedge crown and mast, the entrance arch and the tram articulations. Move bounded surf bands, cloth and tram doors or carriage bodies on ride time. Keep water and flags readable in low detail and dispose of course textures and geometry on exit. Capture the six viewpoints and measure both tablet sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Sydney Harbour Fireworks (#2224)

The class fixes the itinerary at 12.45 km. Keep the paired steel arches and pylons fixed to the bridge deck while the waterfront approach opens views of the Opera House and CBD. Boats, foreshore crowds and fireworks occupy distinct depth layers. Reference photographs establish the colour, shape and spacing; game views set legibility above the rider.

| Rider view | References | Design |
| --- | --- | --- |
| Circular Quay, 0.12 km | Real 06, 08, 09 and 14. Games 01 and 04. | Wharf gates and a lit three-masted ship frame a green and yellow ferry moving across Circular Quay. |
| Bennelong Point, 2.36 km | Real 01, 04, 08 and 10. Games 03 and 05. | Overlapping shells rise above glazed concert halls, broad steps and a busy waterside terrace. |
| Granite pylons, 4.58 km | Real 07, 09 and 12–15. Games 01 and 03. | The rider passes the gabled warehouses of Campbell’s Cove with the granite towers and steel arch ahead. |
| Midnight over the span, 6.77 km | Real 01–06 and 11. Games 01 and 04. | Midnight bursts light up the lattice above six lane signals and a double-deck train. |
| Bridge waterfall, 9.23 km | Real 02, 04, 07 and 11. Games 02 and 05. | A golden curtain falls below the bridge between the granite pylons, with coloured bursts above the arch. |
| Milsons Point, 12.13 km | Real 03, 06, 08 and 15. Games 02 and 04. | The illuminated wheel rises behind Luna Park’s entrance towers and waterfront arcade. |

Separate the two approach turns in plan so that a returning road cannot pass through the rider. Fit the parapets to the grade. Model the 503 m opening as two 28-panel trusses with a narrower waist at the crown. Add paired hangers, overhead crosses, six lane signals and a train outside the road. Anchor the stepped granite pylons to the shore. The deck follows the workout profile, so the distance to the water is compressed. Render bounded batches of sparks and falling lights on ride time. Smoke and harbour highlights take their colour from the same display. Keep the Opera House shells distinct behind the foreshore, and provide an open sightline to the Luna Park entrance. Release all geometry, textures and instance buffers with the course. Capture six fixed rider views and measure both tablet sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Mount Teide (#2227)

The existing Teide street supplies the summit, Roques, cable and sea of clouds. Place these on a continuous 13.50 km centre line with the TF-24 cut, Roque Cinchado and observatory at distinct distances. The Race catalogue resolves mount-teide to teide. The world library loads the course GLB, centre line, textures and moving models when Race enters the course.

| Rider view | References | Design |
| --- | --- | --- |
| Canary pine approach, 0.12 km | Real 03, 05, 06 and 11. Games 01 and 03. | TF-21 threads between deep green Canary pines on dark scoria. Recessed rose stone blocks guard the bend under a clear blue sky. |
| Above the cloud sea, 2.78 km | Real 06, 11, 12 and 15. Games 01 and 05. | A rust-coloured park marker stands at the timber rail. The inversion rolls below the shoulder into the blue distance without a visible edge. |
| La Tarta, 5.31 km | Real 02, 03 and 07. Games 02 and 04. | A broad cream wedge dips between ochre ash and charcoal beds on the right. Timber follows the gravel toe beside three climbing riders and scarlet flower spikes. The camera keeps following the lane as the rider passes the cut. |
| Roques de García, 7.93 km | Real 01, 08–10, 13 and 14. Games 03 and 04. | Roque Cinchado rises from a broken red rock spur opposite the ochre chapel and low Parador roofs. Guajara steps up behind the buildings. |
| Llano de Ucanca, 10.48 km | Real 01, 08, 12–15. Games 02 and 05. | A blue and white cabin travels between steel lattice supports above black lava. Red tajinaste and pale flowering broom flank the road below the summit. |
| Izaña observatory, 13.19 km | Real 03, 04, 06 and 15. Games 01 and 04. | A square VTT tower with a projecting gallery rises above the smaller domes. GREGOR and the round THEMIS cap step along the ridge under blue sky. |

Maintain one daylight sky above the full length of the climb. Let the summit’s snow streaks show through gaps in the lower pines. Ground the rock spur and the observatory terraces on the same modelled slopes as the road. Set a late spring palette with pale broom and red tajinaste against the dark flow fronts. Keep the geometry out of the rider’s lane. See the [Teide field references](../../../worlds/teide/SOURCES.md). Model the towers, domes, lava tongues and tajinaste at their roadside scale. Give the cloud deck bounded motion below the road, with the cable car on its own wire. Merge static details by section, keep the summit visible on low, and dispose of the actors, textures and materials on exit. Capture all six rider views. Advance distance while measuring submitted frames through both sixty-second benchmarks. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Mount Tamalpais (#2226)

The existing world supplies wet asphalt and a fog palette. Race needs a selectable map and a continuous climb. Resolve mount-tamalpais to the tamalpais course and load its GLB, centre line and Marin scenery with the lazy world renderer. Rise from 150 m to the 784 m summit over 12.149 km, weighting slope by each original stage’s target resistance.

| Rider view | References | Design |
| --- | --- | --- |
| Muir Woods approach, 0.12 km | Real 03, 08 and 09. Games 01 and 02. | In Muir Woods, the striped climb passes a stone and timber marker, shaded fern banks, fallen logs and groups of furrowed redwoods. |
| Panoramic Highway, 2.31 km | Real 01, 08 and 09. Games 01, 03 and 05. | A club group pedals past the green Four Corners direction board with a steel rail above the wooded valley. |
| Marine inversion, 4.77 km | Real 02, 05, 06 and 15. Games 03 and 04. | A spreading oak stands above the moving inversion while patches of green chaparral break up the sunlit grass. |
| Golden Gate turnout, 6.95 km | Real 01, 02, 06 and 13. Games 03 and 04. | Two vermilion Golden Gate towers and hanging cables cross a misty arm of the bay with San Francisco behind. |
| Ridgecrest Boulevard, 9.42 km | Real 07, 10–12 and 15. Games 03 and 05. | Lines of white surf approach the curve of Stinson Beach below chaparral on Ridgecrest Boulevard. |
| East Peak, 11.92 km | Real 04, 12–14. Games 02 and 03. | The fire lookout rises on a stone crag opposite the timber Gravity Car Barn and its maroon carriage. |

Caribana keeps its landmark skyline fixed and its near participants dimensional. Here the far Pacific and bay stay fixed while the trees, gravel turnouts, bridge towers and fire lookout have separate geometry. Local rider joints share the ride clock with the fog and surf. Merge the static trunks and rail sections, bound the club group, and release every course allocation on exit. Compare six rider views on low detail and count frames submitted during sixty seconds of moving tablet footage in both benchmark sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Lake Tahoe (#2225)

The original TahoeStreet repeats 360 m of shoreline. Retain its clear summer light, paddleboarders, granite and snow while placing the coves, island and marina at distinct distances along the 19.75 km class. The Race catalogue resolves lake-tahoe to tahoe. The world library loads courses/tahoe.course.json and courses/tahoe.glb only on entering the course.

| Rider view | References | Design |
| --- | --- | --- |
| The shore highway, 0.12 km | Real 01–05 and 15. Games 01–04. | The double yellow highway bends between granite and a weathering steel trail bridge. Trout panels line the lake rail below a continuous sky. |
| Sand Harbor, 3.82 km | Real 06, 08, 09 and 11. Games 02 and 05. | Four small trees grow from the slanted crown of Bonsai Rock. Pale boulders cluster along turquoise shallows above a visible lake bed. |
| Zephyr Cove, 7.18 km | Real 08, 10 and 12. Games 02 and 04. | Kayakers paddle between a sandy rental beach and a timber pier. The white decks, twin stacks and red sternwheel of the M.S. Dixie II stand clear of the rider. |
| Emerald Bay overlook, 11.24 km | Real 04, 05, 07 and 14. Games 01 and 05. | The open windows of a roofless stone tea house crown Fannette Island. A rocky spit points into a bay framed by forested headlands and a snowy ridge. |
| Tahoe City marina, 15.63 km | Real 03, 10, 12 and 13. Games 03 and 05. | White hulls rock beside finger piers. Masts, a fuel kiosk and dormers on a green metal roof rise above the moorings, with curved sails farther out. |
| East Shore pines, 19.38 km | Real 01, 02, 06 and 15. Games 01, 03 and 04. | Jeffrey pines shade the double yellow lines and a needle-covered bank. Granite, low brush and a yellow curve sign frame a last opening onto the lake. |

Blend the upper Sierra panorama into the sky. Preserve the existing road, grade and chase targets. Break up the forest with a Spooner Meadow clearing and west shore timber piers. Place dimensional boulders at the waterline and vary pine trunks and crowns along the road. Grade the water from clear shallow sand to deep blue according to distance from the shore. Batch the static roadside objects, keep the paddle, water and hull animations bounded and release the assets on exit. Compare six rider views, then measure submitted frames for sixty seconds on low/WebGL2 at the highway and marina. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Tel Aviv Promenade (#2228)

The existing seafront preset supplies the warm light. The Race catalogue resolves tel-aviv-promenade to telaviv and loads the 10.70 km authored course from the world library. Place the pool and sailboats near the northern start, the courts and cafés on distinct beaches, and the Jaffa headland at the southern end.

| Rider view | References | Design |
| --- | --- | --- |
| Herbert Samuel promenade, 0.12 km | Real 01–05 and 07. Games 01 and 03. | A dashed red cycle lane and circular stone paving pass pale palms, paired globe lamps and the changing blue, gold and coral fins of a seafront hotel. |
| Gordon Pool and marina, 2.08 km | Real 04, 07, 12 and 15. Games 01 and 02. | At Gordon Pool, four long and three shorter lanes lead into an aqua basin. White parasols overlook a timber deck, a splash pool and a marina of bobbing sailboats. |
| Frishman Beach courts, 4.25 km | Real 06, 08 and 09. Games 02 and 04. | Blue tape outlines the sand court. A yellow-edged net divides two teams as the volleyball rises above them. Matkot players swing wooden paddles beside the court. |
| Beachfront cafés, 6.47 km | Real 01, 03, 09, 10 and 14. Games 01, 03 and 05. | A turquoise café and its counter sit under slatted timber shades. Warm lights cross the terrace above tables, parasols and chairs. |
| Banana Beach, 8.36 km | Real 09–14. Games 03 and 04. | Golden reflections break up the sea below a single setting sun. White surf rolls towards the lifeguard station, surfboards and flagpoles on the wet sand. |
| Old Jaffa, 10.41 km | Real 10–13. Games 02 and 05. | A planted bank and stone promenade frame the approach to the clock tower. The bell tower and tiered sandstone houses overlook the masts and small fishing boats of Jaffa. |

Keep Caribana’s fixed skyline and animate a small group in the near field. Tile the stone circles at walking scale, keep the shore and breakwaters continuous and layer the coastal town behind the beach. Group the hotel elevations, palms and shade shelters by course section. Share the court, sailboat and foam materials, animate from ride time and release every course resource on exit. Compare six reference positions. Count submitted frames and advancing distance in both sixty-second benchmarks. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Tempelhof Field (#2229)

The legacy Tempelhof street already depicts the broad runway, kites and radar tower. Carry those into the 12.909 km Race course, with distinct apron, community garden and taxiway sections. The catalogue resolves tempelhof-field to tempelhof; Race loads its Blender geometry and matching centre line, then the low-tier scenery on entry.

| Rider view | References | Design |
| --- | --- | --- |
| Runway threshold, 0.12 km | Real 01–05, 14 and 15. Games 01 and 03. | White piano keys and worn ochre chevrons cross the runway. A pink circuit line follows the edge past inset lights and narrow black distance boards. |
| The terminal apron, 2.48 km | Real 06–09, 14 and 15. Games 02 and 03. | Sliding mint doors and square sandstone stair towers step around an apron of pale slabs. Steel trusses carry the airport name above the dark gates. |
| The kite runway, 4.91 km | Real 01–04, 11 and 14. Games 01 and 04. | A black-edged yellow foil pulls a helmeted skater. Other wings bank beyond a pink dash and bicycle, skater and runner markings. |
| Allmende-Kontor gardens, 7.16 km | Real 10–13. Games 01 and 05. | Sunflowers rise from slatted beds beside a pale garden sail, timber shelters and a red field café. Joggers keep to the edge of the ring road. |
| Skylark meadow, 9.52 km | Real 05–07 and 11–15. Games 01, 02 and 04. | Berry-red habitat markers front wild grass. The TV tower and church spires rise over homes and treetops beyond the striped circus tents. |
| The windsock taxiway, 12.64 km | Real 01–05, 09 and 14. Games 03 and 05. | An orange-red and white windsock pulls across the sky above yellow stand boards. A retired blue-bellied passenger plane rests behind a fence. |

Keep [the skyline and the two long strips](../../../worlds/tempelhof/SOURCES.md) legible between landmarks. The workout unfolds the park into consecutive straights. Bring Cabuwazi, the Allmende plots, the retired aircraft and the terminal into separate bends and approaches. Preserve the narrow yellow taxiway line through turns. Mark the circuit in pink along the open runway. Stagger dark treetops against paler housing, then use visible gaps in the trees to reveal the towers. The chase camera follows the local road tangent as it eases towards each scene. Keep the concrete slab pattern continuous through the threshold, use real geometry for the canopy and terminal arc, and merge fence posts, beds and hangar details by course section. Share a bounded set of actors, kite lines and park furniture, animate on ride time and release all resources on exit. Compare six rider views and collect sixty seconds of submitted-frame timings for each tablet section. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Teotihuacán (#2230)

Use the historic Threshold Pyramid plan to space out the ceremonial axis over 22.275 km. Keep the Sun pyramid on the east side and the Moon pyramid beyond the finishing plaza. Stretch the distances between monuments to follow the class while retaining each building’s proportions. The map catalogue selects the authored centre line and a lazily loaded scene on Race entry.

| Rider view | References | Design |
| --- | --- | --- |
| La Ciudadela, 0.14 km | Real 10, 12–14 and game 01 | Serpent heads project from the sloped masonry of the southern enclosure. The first platform leaves an open sightline north. |
| Calzada de los Muertos, 4.20 km | Real 01–05, 14–15 and games 03 and 05 | Parallel platforms frame a straight strip of packed earth. Low agave and nopal grow in the verges below the distant ridge. |
| Pirámide del Sol, 8.48 km | Real 06, 08–10 and game 02 | Five broad levels rise around the central stair on the east side. Recessed masonry and small chinking stones catch the morning light. |
| Morning balloons, 12.78 km | Real 03, 06, 11 and games 02 and 03 | Striped balloons drift across the mountain silhouette, well above the low terraces. Their envelopes, ropes and baskets read against the clouds. |
| The vendors’ court, 17.45 km | Real 07, 10–13 and game 04 | A hat seller and visitors animate the edge of the avenue beside craft blankets, shaded tables and a pepper tree. |
| Plaza de la Luna, 22.05 km | Real 01, 05, 12, 14–15 and games 01 and 05 | The spreading staircase and nested platforms of the Moon pyramid close the avenue below Cerro Gordo. |

As in Caribana, separate the fixed distant ridge, middle-distance landmark geometry and close moving figures. Model the terraces, central stairs and serpent relief in depth. Share textured walls and baked masonry shadows across all levels. Merge low platforms by course section, keep landmark silhouettes at distance and release all actor geometry and materials on exit. Compare six riding positions and measure the southern enclosure and Sun pyramid over separate sixty-second windows. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Times Square New Year's Eve (#2231)

Stretch the Broadway approach and crowd pens to fit Give Me One Minute’s 8.70 km course. Build the physical bow tie where Seventh Avenue crosses Broadway. Keep the One Times Square wedge, rooftop mast and crystal ball fixed in world space. The catalogue resolves the map to the authored course and Race loads the nighttime scenery on entry.

| Rider view | References | Design |
| --- | --- | --- |
| Broadway approach, 0.12 km | Real 02, 04, 11–13 and games 03 and 05 | The dark road and yellow lane stripes run between illuminated shop windows, theatre marquees and deep rows of office windows. |
| The billboard canyon, 1.74 km | Real 02–05, 11–12 and games 01, 03 and 05 | Wraparound LED panels alternate red, blue and gold artwork on different buildings. Broken bands of colour reflect from the asphalt. |
| Duffy Square, 3.38 km | Real 03–05, 11, 14 and games 02 and 04 | The TKTS red steps rise across the Broadway and Seventh Avenue bow tie. Crossing stripes frame the narrow end of the wedge. |
| The crowd pens, 5.19 km | Real 01, 06–08, 13–15 and games 02 and 03 | Blue police barricades, officers and camera crews line the cleared lane. Winter coats, party hats and condensed breath fill the spectator pens. |
| One Times Square, 7.22 km | Real 02, 06–07, 09–10 and games 01 and 05 | A live countdown ticks beneath the illuminated faceted ball. The ball slides along the rooftop mast as spectators look up. |
| Midnight on Broadway, 8.52 km | Real 01, 06–10, 14–15 and games 01 and 04 | The 2027 sign shines above the clearing. Coloured paper flutters into the light and gathers on the marked road by the barriers. |

Use warm canopies and vertical theatre signs at the first crossing. Show original playbills the right way round on both sides, with a curved LED corner and a lit band above the crowd. Give the booth 27 widening red glass steps, silver rails and matching upright signs. Leave a sightline from the cleared avenue to its monument. Separate the broadcast platform, camera operators and vans from the moving rider. Mount clocks on open trusses. Put the tower in the run-out beyond the 8,700 m line so neither the front panel nor the building cuts through the end of the ride.

Use the Caribana crowd and skyline depth arrangement to separate shoulder-height barricades, crowd pens and towers. Chunk the street fronts and repeat original LED artwork over distinct planes. Bake reflection colour and lettering into the low-tier surfaces, share crowd cutouts, and bound the number of moving confetti sheets and breath sprites. Derive the countdown, ball drop and moving effects from the race clock so pause holds every element. Compare six rider views and sample sixty seconds at each tablet position. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Toronto Waterfront Trail (#2232)

Keep downtown on the north side of Queens Quay and open Lake Ontario to the south. Set the tower core, observation decks and antenna to Caribana’s 553 m proportions. Build the Rogers Centre roof separately so its pale dome remains distinct against the glass condo frontage. Space the trail landmarks along the 13.075 km historical class profile.

| Rider view | References | Design |
| --- | --- | --- |
| Queens Quay trailhead, 0.14 km | Real 01–03, 10–11 and games 01–02 | Lake-blue and green stripes follow the red Martin Goodman Trail under the CN Tower. A jogger passes granite paving and long timber benches on red brackets. |
| The Queens Quay streetcar, 2.63 km | Real 01–03, 12 and games 01, 02 and 04 | A five-section red and white 509 glides past glass balconies, its raised pantograph touching the overhead wire. A silver shelter marks the stop on Queens Quay. |
| Simcoe WaveDeck, 4.91 km | Real 01, 03–04, 12, 15 and games 03 and 05 | Two compact timber swells lead up from the level walkway at Simcoe WaveDeck. Silver handrails frame a three-masted schooner across the slip. |
| HTO Park, 7.05 km | Real 04, 08, 11 and 14 and games 03–05 | Yellow ribbed sunshades and sloping timber chairs dot the sand beside the grassy mounds of HTO Park. Railings mark the lake edge. |
| Jack Layton Ferry Terminal, 9.88 km | Real 05–06, 09, 12–13 and 15 and games 02–03 | The white island ferry passes the red gable of Pier 6 and the blue Jack Layton Ferry Terminal canopy. Blue water reaches the pier below its wake. |
| Sugar Beach, 12.81 km | Real 07–08, 12–15 and games 03 and 05 | Pink scalloped umbrellas and white Muskoka chairs flank the striped rock at Sugar Beach. Jets rise and fall from the granite maple leaf beside the promenade. |

Caribana’s skyline, middle-distance street activity and close silhouettes guide the composition. Render the glass balconies and foliage on shared original atlases. Build curving WaveDeck ribs, streetcar rails and umbrella canopies in sectioned geometry. Reuse the Toronto tower dimensions and silhouette. Float the double-ended ferry at lake level, run the streetcar along its own rails and keep joggers on the trail shoulder. Tie motion to ride time, bound actor counts, release all materials, and measure both sections for sixty seconds. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Tremola, Gotthard Pass (#2234)

Climb from the Leventina side to 2,106 m in 10.875 km. Carry the historic Low Cadence Workout stages into the Race catalogue. The carriageway reverses on granite terraces while the Ticino runs down the valley. Build the hospice and lake into the finishing plateau.

| Rider view | References | Design |
| --- | --- | --- |
| The historic road, 0.14 km | Real 01–03, 08, 12 and games 01–02 | The rose porphyry line and overlapping granite fans run between tapered marker posts, a red-capped distance stone and wildflowers. |
| Val Tremola turns, 2.34 km | Real 02–06, 10–13 and games 02–04 | The returning road climbs above massive dry-stone retaining walls. A series of parallel terraces wrap around projecting rock faces. |
| The Ticino crossing, 4.61 km | Real 06, 09, 11–13 and games 03–04 | See the old arch broadside with wedge-shaped stones, a turquoise current, white rapids and split granite blocks. |
| Airolo overlook, 6.55 km | Real 04–05, 08, 10–13 and games 03–05 | Look down across the campanile, houses and open-spandrel concrete viaduct to a succession of blue ridges. |
| The PostAuto bend, 8.46 km | Real 01–03, 06–07, 12 and games 02–03 | A yellow postbus with a protruding bonnet and split glazing rounds the bend near a burgundy touring car. A road cyclist climbs at low cadence alongside the granite edge stones. |
| The summit hospice, 10.69 km | Real 08, 13–15 and games 03–05 | The old hospice has a cream gable, metal roof, dormers and bellcote. The pink hotel and museum stand separately on a flagged terrace beside the lake. |

Keep the old road on its workout centreline. Form a shoulder, a cut and a fall on the terrain at each station, and carve channels and basins below water level. Extend the silhouettes with irregular, overlapping ridges so the peaks do not repeat across the sky. Blend moving camera aims smoothly on both sides of the six views. Use the [photo study](../../../worlds/tremola/SOURCES.md) for proportions.

Adapt Caribana’s separation of fixed landmarks, moving middle distance and textured foreground. Lay the setts by distance along the road and across its width to keep the fans aligned through each bend. Model the curved wall, edge stones, arch and viaduct in depth. Share a small fleet and cyclist geometry and animate from the ride clock. Use original artwork for stone, vehicles and the hospice with the world folder retaining source attribution. Release resources on exit and measure sixty seconds in each tablet section. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Col du Tourmalet (#2233)

Map the Four Minute Devils class to 10.400 km of climbing above La Mongie. Set the upper end of the climbing profile to 2,115 m. Use the stage resistance to shape each ramp and recovery. Keep the meadow, observatory ridge and summit sculpture in distinct depth layers as the road reverses on the upper slope.

| Rider view | References | Design |
| --- | --- | --- |
| La Mongie, 0.14 km | Real 04, 11 and 15 and games 01 and 04 | The road climbs between concrete ski apartments and a lift station. Empty summer chairs run toward the first bare-green ramp. |
| The devil’s ramp, 2.17 km | Real 01–03, 09 and 13 and games 02 and 05 | The red-horned devil jogs beside the rider with his trident raised. Chalk names and orange Basque flags mark the steep lane. |
| The grazing slopes, 4.32 km | Real 03, 06, 10–12 and 14 and games 01 and 04 | A flock grazes below grey scree, with a cow and pony at the verge. A yellow-and-white borne gives the kilometres to the summit. |
| Pic du Midi, 6.65 km | Real 06, 09–11 and 14 and games 01–02 | White observatory domes and the mast break the upper ridge. The climb leaves a shallow layer of mist below the next bend. |
| The painted hairpin, 8.64 km | Real 01–03, 06–09 and 13 and games 03 and 05 | Polka-dot and orange jerseys line a chalk-covered corner. Basque and French flags ripple at the roadside above the valley. |
| Le Géant du Tourmalet, 10.22 km | Real 05–08 and 14 and games 02 and 05 | The silver cyclist stands above the 2,115 m pass sign. The rim of the saddle frames the crowd, downhill road and high peaks. |

Use the Caribana tablet crowd batching and landmark silhouettes for the finish. Separate the close trident, flags and yellow bornes from grazed slopes and distant mist. Sculpt the cyclist and bicycle in three dimensions, texture the concrete resort and weathered road, and share crowd cutouts by section. Animate chairs, flags and the devil on ride time. Release textures and geometry on exit. Compare six rider views and time both tablet sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Trollstigen (#2235)

Use the [six rider studies](../../../worlds/trollstigen/README.md#six-rider-studies) to separate the wooded valley, cliff cuts and exposed summit. Follow the road with the guard stones, retaining walls and wet shoulder markings. Leave an opening in the slope under the bridge. Split the torrent around ledges above the arch, then narrow it into a gorge. Tuck traffic into the passing bay. At the top, step the path down to a second lookout and fold the café roof above the water terraces. Keep the horizon continuous as the camera swings between traverses.

The map catalogue and course renderer currently have no Trollstigen entry. Restore its historical class plan, expose the climb through Race and load its assets only after selection. Trace 12 km from Isterdalen to the summit. Lay eleven direction reversals into the route itself so riders encounter the same bridge, peaks and valley from different angles.

| Rider view | References | Design |
| --- | --- | --- |
| The Isterdalen approach, 0.14 km | Real 01–03 and game 01 | A narrow wet road climbs out of green Isterdalen between the dark walls of the U-shaped valley. |
| The lower switchbacks, 2.45 km | Real 02–07 and games 02–04 | The next return bend cuts across the grey wall above the rider. Individual stone parapet blocks mark the exposed edge. |
| Stigfossen bridge, 4.98 km | Real 07–09, 12 and game 03 | Water drops in white ribbons from the cliff above the stone bridge and rejoins the torrent below the arch. |
| Tourist traffic, 7.28 km | Real 04, 09–11 and games 01–02 | A camper van leads a car and touring motorbike around the narrow upper bend. |
| The upper skyline, 9.45 km | Real 01, 07, 12–15 and games 03–05 | Separate Kongen, Dronninga and Bispen silhouettes rise through moving cloud, with summer snow caught on ledges. |
| The summit overlook, 11.78 km | Real 05, 07, 12–15 and games 04–05 | Visitors stand on a rusted steel cantilever over Isterdalen. The low visitor centre follows the line of the upper stream. |

Use Caribana’s fixed skyline and merged static detail for the named peaks, retaining walls and platform. Map original granite and heath textures across terrain in world coordinates. Keep water and cloud motion tied to elapsed ride time and share geometry across the three traffic vehicles. A tier change or route exit releases the meshes, materials and textures. Capture the six positions through Race on low and measure sixty seconds each on the approach and traffic bend. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Dutch Tulip Fields (#2236)

The Race catalogue and native course registry currently lack the Dutch Tulip Fields entry. Restore Easy Cadence Workout for the 10.1 km ride. Build the polder as large rectangular plots with exposed soil between crop rows and only a metre of relief at minor crossings. Preserve long sightlines by drawing mills beyond the local detail window.

| Rider view | References | Design |
| --- | --- | --- |
| Bollenstreek road, 0.14 km | Real 01–04, 11 and games 01–02 | Dense red, yellow and white rows rise above sandy furrows beside the unmarked lane. A red-edged cycling sign and flower stall stand under an unbroken spring sky. |
| The drainage ditch, 2.16 km | Real 04–06, 10, 15 and games 02–03 | An ochre steel cycle bridge crosses the water beside the lane. Clipped willows, reeds and dark banks break up the reflected sky. |
| Keukenhof mill, 4.17 km | Real 08, 12–13 and games 01, 04 | Cream sail beams and open lattice turn above a white gallery with sloping supports. A brick base, yellow flowers and a white drawbridge face the canal. |
| The mixed bulb beds, 5.89 km | Real 05–07, 09, 14 and games 02–04 | Bands of blue hyacinths contrast with yellow and cream daffodils. Visitors stop with their bikes to photograph the blooms from the verge. |
| The bulb farm, 7.64 km | Real 01, 03, 10–11, 15 and games 03, 05 | An upright cyclist pedals an orange city bike past a stepped brick gable, shuttered bulb shed and row of poplars. |
| The windmill sprint, 9.92 km | Real 07, 12–15 and games 01, 04–05 | Green trim, a low thatched body and long ground sails mark the second mill. A moored boat and a timber fence border swaying red and white fields. |

Use Caribana’s separation of textured foreground, moving middle-distance subjects and fixed horizon. Model the tapered smock and gallery in depth, share geometry across the four sails, and group nearer bloom heads and distant planted rows separately. Willow trunks, water banks and farm buildings establish parallax. Load artwork with the course and release materials, textures and geometry on exit. Compare the six marked rider views and measure both sixty-second sections on the low tier. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Utrecht Bike City (#2237)

Interpret Utrecht as a sequence of recognisable places, with distances adapted to the workout. Bind the historical class to a 22.59 km route with short rises at canal bridges. Give the water, wharf, cellar fronts and upper road separate heights, seen together from the opposite bank. Use a fixed Dom Tower with square lower tiers, an open octagonal belfry and a spire.

| Rider view | References | Design |
| --- | --- | --- |
| Oudegracht aan de Werf, 0.14 km | Real 01–03, 10, 13 and games 01–02 | Over the iron railing, stone steps descend to red café parasols and a tour boat sits below the vaulted cellar doors. |
| The Dom Tower approach, 4.25 km | Real 01, 04, 12–13 and games 02–03 | Shop awnings frame the clock, the open octagonal lantern and the slate spire. Widen the real Jacob van Eyckpassage to clear the whole cycle lane and camera. |
| Stationsplein bicycle garage, 8.36 km | Real 05, 07–09 and game 05 | A sweeping glass station wall frames seven flared supports and a scalloped canopy of 49 round cushions. Timber fins and a ramp flank the illuminated double racks. |
| The red cycle lane, 12.32 km | Real 05–07, 12, 15 and games 03–04 | A cross street opens on both sides. White crossing blocks, give-way triangles on the approaches, a rainbow crossing and striped signal poles flank the cycle route. |
| Nieuwegracht bridge, 16.78 km | Real 02–03, 10–11, 14 and games 01, 04 | A single brick arch carries iron X braces and parked bikes. A paddler passes the tour boat under closely spaced lindens. |
| The wharf finish, 22.32 km | Real 01–03, 10, 13–14 and games 01–02 | Oudaen’s stepped silhouette rises over warm café lights. Two blue-lit brick arches are reflected in the canal. |

Use the surveyed Dom proportions and simplify the stonework for a moving rider. Build cellar-front walls and narrow canal houses in runs with varied shop fronts, roofs and planting. Keep the red lane and the view through the Dom free of scattered plants. Share geometry for the garage racks, boats and street traffic, render distant landmarks at low detail, and release the course-specific resources on exit. Capture the six rider locations and measure the two tablet sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Valais Ski Stations (#2238)

Restore the historical Zone 2 class to the Race catalogue and give the world its own lazy native scene. Follow twelve kilometres of station road with a gradual climbing profile. Hold the glacier skyline fixed as the road turns. The resort architecture and empty lift infrastructure belong on the rolling green slopes below the peaks.

| Rider view | References | Design |
| --- | --- | --- |
| The summer meadow, 0.14 km | Real 03–05, 11, 13 and games 01–02, 05 | Alpine daisies edge a smooth tarmac road. The Matterhorn and Weisshorn rise above the sunny green pasture. |
| Grimentz granaries, 2.35 km | Real 06–08, 10 and games 02–03 | Dark larch chalets carry red window boxes. A stone-roofed mazot stands on mushroom-shaped stone supports. |
| The idle ski lift, 4.65 km | Real 04–05, 11–12 and games 01–03 | Empty chairs hang over a summer piste between pylons. Larch and pine mark the edge of the meadow. |
| The Hérens pasture, 6.73 km | Real 03, 09, 11 and games 02, 04–05 | A black cow grazes near her calf. The brass bell beneath her collar swings as she lowers her head. |
| The PostBus junction, 8.92 km | Real 01–02, 05–06, 12 and games 01, 03–04 | A yellow postal bus rounds the hairpin near a yellow hiking sign. The white village church rises beyond the bus. |
| Rhône valley overlook, 11.76 km | Real 11–15 and games 02, 04–05 | Beyond the stone parapet, terraced vineyards descend to the wide Rhône valley and snow-covered skyline. |

Adapt Caribana’s fixed horizon, varied middle distance, animated foreground and shared materials. Build peaked roofs, wooden galleries, stilt footings, chairs and cables in depth. Keep summer lift machinery stationary. Animate the cow’s head, bell and bus from the ride clock, gate the bell audio on the rider’s sound setting, and release media and GPU resources on exit. Compare all six positions and measure both 60-second tablet sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Valparaíso Stairways (#2239)

Use connected streets, retaining walls and a continuous sky across these views. Turn each stair mouth toward approaching riders. Keep the lower landing inside the kerb on the pedestrian side. Put the church and café on the upper terraces, with the murals behind the steps. Set El Peral on a steep planted bank with two parallel tracks, level tricolour cars on inclined underframes and an open station beside Palacio Baburizza. The trolley has its own paved lane on the plaza side and two trailing collectors. Line the last terrace with green ironwork above layered roofs, smaller launches, a loaded ship and blue gantries. Use the [street and harbour studies](../../../worlds/valparaiso/README.md) for the proportions and colours.

Restore the historical Reverse Steps class to the Race catalogue and register a lazy native hillside course. Use the hard intervals for the climbs and the lighter stages for the descent through the port neighbourhoods. Set the stairs apart from the road so all twenty-four stages remain rideable. Place the rails, wires, stacked houses and port beyond them at distinct depths.

| Rider view | References | Design |
| --- | --- | --- |
| Cerro Concepción lane, 0.14 km | Real 01–04, 07 and games 01–03 | Sunlight catches the yellow and turquoise corrugated houses. A tangle of wires crosses the street between painted timber balconies. |
| Pasaje Piano, 5.18 km | Real 06–08, 15 and games 02–04 | White risers and black piano keys climb a pedestrian stair beside the rideable lane. A rail and an original mural wrap the landing. |
| Ascensor El Peral, 10.35 km | Real 03–05, 09–10 and games 02–03 | Wooden funicular cars pass each other on steep rails beside the road. The port appears between the houses below the station. |
| Cerro Alegre murals, 14.82 km | Real 02, 06–08, 14 and games 01, 03–04 | Original painted walls and rainbow steps frame a hillside cafe, an artist at work and a street dog. |
| The trolleybus bend, 20.14 km | Real 03–04, 07, 11–12 and games 03–05 | A cream and green electric trolleybus follows its overhead wires on the lower street under the cerros. |
| Paseo Gervasoni, 26.41 km | Real 02, 05, 11–15 and games 01–02, 05 | Iron mirador railings overlook hillside roofs, working harbour cranes and a container ship under the pink Pacific haze. |

Use Caribana’s fixed landmarks, worn street surfaces and ride-clock motion for the mirador, layered street scenes, two ascensor cars and trolleybus. Give the stepped risers and murals their own UVs. Share geometry across houses and wires; release the course art, geometry and materials on exit. Match all six locations and measure the opening and busy funicular sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Las Vegas Strip (#2240)

The existing VegasStreet class scene supplies the Welcome sign, cruising traffic, signals and lit fountains on a repeating street. Race currently lacks a persistent Las Vegas Boulevard course in its catalogue and renderer. Restore Quick HIIT Sprint Workout, reuse the sign artwork and place the named landmarks in order along nine kilometres.

| Rider view | References | Design |
| --- | --- | --- |
| The Welcome sign, 0.14 km | Real 01, 06, 08–09 and games 02–03 | A warm bulb border and seven round letters surround the Welcome sign beneath its star. Beyond the planted median the Luxor beam rises into a continuous dark sky. |
| New York-New York, 1.86 km | Real 01–04, 06–08 and games 01–03 | Art Deco setbacks, red coaster track and a Brooklyn walkway mark the west side. The limousine cruises past the sign lights. |
| Bellagio fountain lake, 3.84 km | Real 02, 10–11, 14–15 and games 03–05 | Fans of white spray rise above the west lake. Their reflections follow the moving jets under the curved hotel and its single luminous cupola. |
| Paris and Caesars, 4.78 km | Real 02, 04–06, 12 and games 01, 03–04 | The cobalt balloon and amber tower rise above mansard roofs opposite a classical colonnade. Neon colours wash across the pavement. |
| The Venetian footbridge, 6.33 km | Real 03, 05–08, 12 and games 03–05 | A lit glass footbridge carries pedestrians above the road. A brick campanile and illuminated arcades overlook the turquoise canal beside the party bus. |
| The northern skyline, 8.81 km | Real 01, 04, 12–14 and games 01–03 | The High Roller turns its level glass cabins over the shops. The STRAT pod and interlocking City Gateway arches frame the last stretch. |

Use Caribana’s fixed skyline and moving detail for the Strat, Eiffel lattice, High Roller, fountain rows and traffic. Group emissive surfaces and bake reflected colours into road materials on low. Draw nearby jets and vehicles from shared geometry, keep distant architecture in broad sections and release all local resources on exit. Compare six rider-height views and measure two moving sixty-second samples. See ADRs 0021, 0023, 0030, 0034 and 0035.

## Pico Veleta (#2241)

Restore the historical class to the Race catalogue and register a native 25.25 km climb. The stage-weighted profile climbs 1,258 m from Pradollano to 3,398 m. The historical class title says 55 minutes; its stages sum to 56 minutes and the ride uses their actual durations. Keep the Granada basin, observatories and Mulhacén as fixed landmarks on the ascent.

| Rider view | References | Design |
| --- | --- | --- |
| Pradollano approach, 0.14 km | Real 02, 05, 12–14 and games 02–03 | Blue Borreguiles cabins hang over a salmon plaza with café parasols, slate roofs and pines. |
| The long switchbacks, 5.47 km | Real 01, 03–05, 08 and games 01–02 | Pale traverses wind above yellow broom and a guardrail beneath the orange Mojón del Trigo observatory. |
| The Granada overlook, 10.62 km | Real 03, 06, 11–12, 14 and games 02, 04 | At a timber rail the Vega fades into the sky beyond pale villages and the blue Canales reservoir. |
| The observatory ridge, 15.26 km | Real 05, 07, 10, 13 and games 02–03 | Four struts rise from the silver bowl against one blue sky. Two optical domes share a white building nearby. |
| The upper barrier, 20.61 km | Real 01, 04, 07–09, 13 and games 01, 05 | A red and white arm rises across the view beside timber huts, pale green vaults and the pointed stone arch. |
| The summit ridge, 24.98 km | Real 04, 07–09, 11, 15 and games 03–05 | A deep blue lake sits in a snow-streaked stone bowl below Mulhacén. The final wheel tracks lead to bare stone. |

Keep the class timing and centreline. The landmark order compresses the real geography. In particular the Hoya de la Mora gate follows the observatory in the race, and La Caldera is brought into the final view. The lift hangs from a sagging pair of cables and the dish turns slowly on its own bearings. On both graphics tiers the upper panorama merges with the sky, the Granada panel tapers into haze and the chase leaves the tyres above the HUD. See [photo study](../../../worlds/veleta/SOURCES.md).

Adapt Caribana’s landmark geometry, surface wear and depth separation to the dish pedestal, village and battered upper tarmac. Share the existing animated course cyclist and simplify the distant ski machinery and snowfields at low tier. Release the local scene on exit. Match six locations and measure the two busiest moving sections. See ADRs 0021, 0023, 0030, 0034 and 0035.

### Lee Valley Velodrome (#2242)

The 8.725 km session covers 34 full 250 m laps and a final 225 m. Use the same physical oval on every lap. Store cumulative distance for the workout and race rankings. Place timber seams along the direction of travel and vary the bank continuously from the straights to the bends. Keep the shared track surface and arena in memory once. Place the crowd behind the glass, with the lower infield visible from the boards. Reuse the shared cyclist kit for close pursuit riders, adding track wheels and aero helmets. Scope the riders, scoreboard, audio and textures to the race. The app's sound preference and ride clock govern the bell and crowd.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Home straight, 0.51 km | Real 02, 05, 06 and game 01 | Pale pine strips run along the riding line. A blue apron separates the boards from the pens. |
| Pursuit bend, 1.58 km | Real 01, 03, 12–13 and game 04 | The outer boards climb to 42 degrees. Three pursuit riders lean together above the red sprinter line. |
| Team pens, 3.14 km | Real 07, 09, 14 and games 02–03 | A coach watches a rider warm up on rollers among spare wheels and the low pen dividers. |
| Roof lattice, 4.69 km | Real 02, 04–05, 11, 15 and game 05 | Arched timber and roof cables cross above the far stands. Floodlights follow the straights. |
| Back straight stands, 6.30 km | Real 07–10 and games 01, 04 | Spectators rise behind clear safety panels. The lit arena screen stays legible across the track. |
| Lap board, 8.51 km | Real 03, 06–08, 12 and game 01 | An official rings the bell beside the start line. The lap board changes as the rider crosses. |

### Venice Beach Boardwalk (#2243)

Keep the pier rooted in the coast and the bike path independent of the wider pedestrian promenade. Rise and fall by four metres of cumulative climb across 6.95 km. Use concrete joint strips, sand and dune variation, palm silhouettes at three depths, and merged shop fronts. Model the Muscle Beach exercise rigs, skatepark bowl profiles, lifeguard tower ramp and the pier on piles in Blender. Animate skaters along the bowl contours, the busker's strumming arm and the gondolas using the ride clock. Dispose of moving meshes and textures on leaving. Benchmark the market and bowls on the normal race route.

Follow the [Venice rider views](../../../worlds/venice/README.md#rider-views). Frame the weight pen against its concrete barbell, group the arcade around a side street, and sink the pool floors below the coping. Leave sightlines to the art and the water across the path. Beyond the boardwalk, separate the blue huts and the Brooks Avenue tower with open sand. Keep the wheel upright above a continuous pier deck. The cabins swing level as the wheel rotates once every 24 seconds of ride time.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Muscle Beach, 0.14 km | Real 01, 04–05 and games 01, 03 | The lifting platforms and steel exercise frames sit inside the open gym fence. Ocean Front Walk runs beside the bike path. |
| Ocean Front Walk, 1.32 km | Real 02–03, 05–07, 09 and game 03 | Painted arcades, souvenir racks and awnings alternate behind a separate pedestrian promenade. Palm trunks frame the sprints. |
| Venice Skatepark, 2.64 km | Real 10–11 and games 02, 05 | Skaters carve through connected concrete bowls below metal coping. Roller skaters pass on the promenade. |
| Venice Art Walls, 3.81 km | Real 08–09, 12 and games 01, 04 | Original painted concrete walls step down to the sand. Buskers play beside benches and strolling spectators. |
| Lifeguard tower, 5.11 km | Real 02, 10, 14–15 and game 02 | A raised blue lifeguard tower faces breaking Pacific surf beyond broad sand. The mountains recede into summer haze. |
| Santa Monica Pier, 6.77 km | Real 13–15 and games 02, 04 | The Pacific Park wheel turns above the timber pier, with the coaster rails and the wooden piles visible along the waterline. |

### Mont Ventoux (#2244)

Fit the climb from the forest below Chalet Reynard to the 1,910 m crest to the class's 8.395 km. Weight the successive gradients by the stage resistance and retain 615 m of total climbing. Root the observatory and mast at the summit and keep their silhouette visible across lower switchbacks. Model the Chalet terrace, memorial steps, stone wall and yellow-capped bornes. Use original rock and panorama artwork, merge roadside forms in track sections, animate the cyclists, cloth and fans on the ride clock and dispose of their resources on leaving the race.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Lower cedar road, 0.14 km | Real 07–09 and games 01, 03 | Patches of shade cross the tarmac between dense cedar stands, the pair of climbing riders and the rough verge. |
| Chalet Reynard, 1.72 km | Real 01, 09, 11–12 and game 01 | The pale two-storey Chalet Reynard and its covered timber terrace face the Sault fork and an open forecourt. |
| Limestone scree, 3.32 km | Real 01–05, 11 and games 02, 05 | Fontaine de la Grave sits in the broken limestone on the right. Yellow and black poles mark the drop on the left. |
| Mistral shelter, 4.94 km | Real 04, 10, 13, 15 and games 02–03 | A fluttering flag marks a low stone wind shelter. Beyond the striped poles, the land falls away to blue ridges. |
| Tom Simpson memorial, 6.83 km | Real 03, 06, 14 and games 01, 04 | Thirteen granite steps lead up the right bank to the memorial and its offerings of bottles and caps. |
| Summit observatory, 8.22 km | Real 01–02, 05, 10–12, 15 and games 04–05 | The red and white mast, square station and timber weather tower stand above a stepped forecourt and cheering supporters. |

### Verona Arena Finale (#2245)

Use the [six rider compositions](../../../worlds/verona/README.md#rider-view-study) to set the skyline, gaps and colours. Seat the vineyard posts on the slope and break the long sightline with low walls. Build the bridge tower over the lane and frame the market with arcades. Exclude generic furniture from these spaces and both ends of the Arena. Keep an open corridor beneath the seating with the pink carpet flush to the ride surface. Share the facade, masonry and spectator atlases between the two detail levels.

The 24 km race starts on the Torricelle, reaches 273 m, then descends to the Adige and the historic streets. Cross a modelled Ponte Pietra above the water. Give Portoni della Bra two open arches and a clock between them. Align an entrance in the arena's two-tier arcade with the racing line. Place the finish inside the ellipse with sightlines across the stepped seating. Real 09 depicts Bucharest and supplies no evidence of Veronese architecture. The ride clock controls the lead riders, river ripples and scarves. Release each scene resource when the rider leaves.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Torricelle climb, 0.14 km | Real 07, 10, 13, 15 and games 01, 05 | Cypresses and vineyard rows open onto red roofs below the climbing riders. |
| Adige overlook, 6.31 km | Real 07, 08, 10 and games 03, 05 | The river curls beneath the terracotta riverfront and the stone and brick bridge. |
| Ponte Pietra, 11.43 km | Real 07, 08, 10, 14 and game 04 | Ride between the stone parapets over the moving Adige, toward the bridge tower. |
| Piazza delle Erbe, 16.72 km | Real 01, 10, 14 and games 03, 04 | The brick Lamberti tower and octagonal belfry rise above market parasols and pink paving. |
| Portoni della Bra, 21.85 km | Real 01, 06, 11, 15 and games 02, 04 | The twin arches and clock lead to the cafes of the Liston behind pink crowd barriers. |
| Arena finish, 23.97 km | Real 02-05, 12, 13 and games 01, 02 | Enter the pink limestone arcade and finish inside the seating bowl under waving pink scarves. |

### Victoria Harbour (#2246)

The originals and credits were restored in commit a3b75bcdf. Use all fifteen photos and five game views in docs/worlds/victoria. Keep the camera 5 m behind the rider in reduced motion. Otherwise turn gently toward the waterfront while the subject is ahead and return to the road on passing. Keep the rider within 6 m of the camera horizontally. Seat both tyres on the tiles 50 mm above the route. Frame the clock from 90 m along the promenade. Extend the top edge of the Victoria Peak panorama above the beams. Bake warm pools every 30 m into the tiles at the twin lamp posts, leaving cool gaps between them. Keep the promenade on the Kowloon side and the skyline and light sources fixed on Hong Kong Island. Differentiate the pier, Clock Tower and bronze statue in geometry. Vary the rail posts, promenade tiling, lamps and photographers at the near distance. Draw all fourteen containers with their freighter as a single rigid group of painted boxes. The original boat artwork, surface reflections and narrow beams share the ride clock and release their drawing resources on leaving. Benchmark both the opening pier and the waterfront during the light show.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Kowloon Clock Tower, 0.14 km | Real 01, 08, 15 and game 03 | The railway clock tower rises between the old pier and the tiled promenade under warm lights. |
| Star Ferry crossing, 1.72 km | Real 08, 11, 12, 15 and games 02, 04 | A green-and-white double-ended ferry moves past the landing, lighting the water beneath its windows. |
| Avenue of Stars, 3.38 km | Real 02, 03, 04, 09 and games 01, 03 | The bronze Bruce Lee figure faces the harbour above star and handprint plaques along the rails. |
| Red-sailed junk, 5.16 km | Real 08, 10, 13 and game 04 | A timber junk crosses below its three red battened sails, with a tug and freighter farther out. |
| Central skyline, 7.18 km | Real 06, 07, 13, 14 and games 01, 04 | The IFC crown, Bank of China diagonals and Central Plaza light stand ahead of Victoria Peak. The lights reflect across the water. |
| Symphony of Lights, 9.18 km | Real 01, 04, 05, 06, 07, 14 and games 02, 05 | Coloured laser fans sweep from the island towers as photographers gather on the Kowloon railing. |

### Vienna Ringstrasse (#2247)

Follow the road grade from 5 m behind the rider. In normal motion ease toward the landmarks on approach, keeping the road ahead in view, and turn back before passing them. Frame the Rathaus at 2.465 km and the Votivkirche at 3.035 km while their towers still lie ahead, then return to the boulevard. Repeat the view on each lap. Seat the tyres and contact shade on the 40 mm asphalt deck. Bake tree shade into the road and paving colours in Blender. Leave the open forecourts in sunlight. Repeat the shared asphalt WebP in world coordinates and release it with the course. Lay a single 5.3 km closed ring with cumulative distance for the 14 km class. Share the boulevard mesh across laps. Keep the trams on their own rails with overhead wire, leaving the cycle path open. Use near summer tree crowns and park fences, middle-distance moving trams and fixed monumental facades. Compose the stepped Parliament portico, Athena pedestal, museum domes, Rathaus spire and Votivkirche towers in geometry. Reuse the original Staatsoper and palace elevations as facade material. Batch the tram body, put a soft shadow below its trucks and draw all ten fountain jets together. Animate the tram, fountain and park rider from the ride clock and freeze each for reduced motion. Release each local resource on leaving.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Wiener Staatsoper, 0.14 km | Real 01, 08, 13, 14 and games 01, 05 | Frame both bronze finials, the copper roof and loggia behind the two fountains. On a striped crossing set grooved rails into concrete on either side of three lanes. Align both sides of the red and ivory tram with one overhead contact. |
| Maria-Theresien-Platz, 1.19 km | Real 03, 04, 05, 14 and games 02, 04 | Turn the long façades to face each other across a cross path with four planted quarters. Slate domes and lanterns rise to either side of the central bronze. |
| Parliament and Athena, 2.02 km | Real 02, 11, 12, 15 and games 02, 04 | Frame the pale robe and gilded helmet against the shadow of eight portico columns. Curve the two ramps up to the portico without disturbing the ten jets. |
| Rathaus and Burgtheater, 2.465 km | Real 02, 09, 10 and games 01, 05 | Open a paved approach between the two parts of Rathauspark. Eight pale statues lead to the long white and red city banners below the clock. Set the surrounding blocks back from the rider’s view of the tower. |
| Votivkirche approach, 3.035 km | Real 03, 05, 09, 10 and games 01, 04 | Frame the two narrow openwork spires and rose window with trees. Leave an open lawn with red chairs in Sigmund-Freud-Park. |
| Stadtpark boulevard, 4.71 km | Real 03-07 and games 03, 05 | Follow a commuter along the green path between mature trees and park railings. Leave a view through the gates to the red and cream flower clock and the arcades of the Kursalon. |

### Westminster Rush Hour (#2248)

Draw repeated vehicle parts, painted panels and wheel spokes in batches. Align the vehicles and their shade with the deck and bus lane. End the extra deck 70 m beyond the finish before it crosses the starting lane. Keep the full route samples. Use the 32 m spacing of the roadside lamps for warm pools on textured wet asphalt. Sample the road by distance and lateral position to carry the light around bends. Show the full rim of the Eye from the approach at 4.34 km. Keep the rider on the left. Follow grade and place the wheels and contact shade on the 50 mm deck. Frame Elizabeth Tower on the approach before the clock rises above the rider. Use gentle arcs beside the statues and the Eye. Keep the road in view on exit, and hold a 5 m chase with reduced motion. Place the bus lane, approach zigzags and parapet lamps on the deck profile and drop the Thames below the pier foundations. Anchor Elizabeth Tower and Parliament to the west bank and the Eye and County Hall to the opposite bank. Use fixed geometry for the clock and its layered crowns, the bridge arches, statues and wheel supports. Give each vehicle a three-dimensional body, wheels, lights and original painted flanks. Sample the road independently under each vehicle. Rotate the Eye on its fixed axle, keeping the capsules upright. Share meshes and materials and release all owned GPU resources when the race ends.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Bridge lamps, 0.14 km | Real 04–06, 15 and games 01, 04 | Triple lanterns and green pierced parapets frame the wet bridge deck. Elizabeth Tower rises at the west landing. |
| Elizabeth Tower, 0.30–0.43 km | Real 01–04, 09, 10, 14 and games 01, 05 | The illuminated four-faced clock and gilded details rise above the red buses. |
| Parliament Square, 1.22 km | Real 09, 10, 13 and games 02, 03 | The route bends beside statues and the square lawn. A taxi crosses the junction beyond the signal. |
| Whitehall, 2.38 km | Real 02, 09, 10, 13 and games 02, 03 | Black cabs and red buses pass lit stone buildings, phone boxes and a zebra crossing. |
| County Hall and London Eye, 4.32–4.62 km | Real 07, 08, 11, 12 and game 04 | The Eye rotates above the South Bank and County Hall reflects its blue-hour light in the Thames. |
| Westminster riverside, 6.12 km | Real 03–06, 10, 15 and games 01, 05 | The Houses of Parliament extend along the river. The green bridge arches stand out against the lit stone. |

### Winnats Pass (#2250)

Aim along the rising ridge at Mam Tor instead of directly across the lane. At 1024 px keep the shoulder span at least 40 px on the approach and exit. Keep the far plane beyond the entire Hope Valley panorama. Bake diffuse sunlight, recess shading and the shadow of the ridge into the slope, crag and lane vertex colours. Use coarse asphalt grain at rider height.

Use the 51 mm road surface for tyre and shadow height. At each cattle grid follow the tops of the bars, easing onto and off the steel. Follow the slope through the ramp. Keep the horizon in view without swinging back toward a landmark once it passes. Disable landmark pans for reduced motion.

Follow the existing race catalogue into a Blender-built course and its own lazily loaded scene. The 13.5 km class includes the approach and high moor around the short climb. Rise 88 m in 440 m across the upper ramp. Share sampled elevation between the camera, bikes, cattle grids and road. Model limestone faces and grass shelves at distinct depths. Scatter small scree and tuft clumps around the bases. Frame Mam Tor from the upper road and the Castleton patchwork from the overlook. Use original grass, rock, walkers and distant valley art. Keep moving limbs near the rider and release textures, geometry and rider resources on exit.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Castleton approach, 0.14 km | Real 09, 13–15 and game 05 | A farm wall, stone cottages and Castleton’s ridge give way to the moorland approach. |
| Lower cattle grid, 4.82 km | Real 01, 05, 06 and games 01, 05 | A steel cattle grid spans the unmarked lane between dry-stone wall ends at the gorge entrance. |
| Crag narrows, 6.38 km | Real 02, 03, 06–10 and games 01, 02 | Grey limestone teeth and loose scree interrupt steep green walls on either side of the kink. |
| Twenty-percent ramp, 7.06 km | Real 01, 04, 07, 10 and games 03, 04 | The road tilts sharply between walkers and climbing cyclists, with sheep on the grassy bank. |
| Mam Tor shoulder, 9.86 km | Real 07, 11, 12, 14 and game 04 | The broken face of Mam Tor stands above a long, exposed green ridge under shifting cloud. |
| Hope Valley overlook, 12.98 km | Real 02, 09, 13–15 and games 02, 05 | Past a low stone wall, the view opens back over Castleton and the small fields of Hope Valley. |

### Wicklow Gap (#2249)

Fit two-metre yellow marks to the R756 and leave breaks for the access roads. Keep the granite gateposts, planted farmyard and stone caps in the same terrain batches as the banks. Bake the open hillside, irregular peat margins and grass groups in Blender, keeping conifers to the lower valleys. The sunny meadows frame a cooler, exposed pass. Leave the animated flock, flag and water clear on both detail settings.

Compress the landmarks along the race profile. Give the intake a cylindrical shaft, railed deck and truss bridge. A dogleg timber walk reaches the summit lookout. On the descent place the roofless Old Hero office across the road from the three Foxrock spoil heaps. At Glendalough set four openings below the round tower cap, with a smaller belfry growing from the west gable of St Kevin’s Church. Keep the sightline across the lake to the opposite wooded slope. [Photographic references and framing notes](../../../worlds/wicklow/scenery/README.md) guide the six views.

Draw the flock in separate batches for wool and facial features, legs and contact shade. Ground the flock on the sampled verge and keep the original grazing and stepping rhythm. Cluster heather and gorse in alternating patches at the verge. Bake cool cloud shadows into peat and road, retain the grain of the tarmac and fit dashed paint to the grade. Lift the eye at Turlough Hill to see water over the bank and hold the view through the turn. Follow the road grade from a fixed distance in reduced motion. Otherwise ease toward each landmark on an arc and return to the road before passing the target. Keep the rider below the reservoir and above the route panel. Place the tyres and contact shade on the R756 surface 56 mm above the elevation profile.

The older street module establishes the race chalk, granite, tricolour, flowers and marshals at the opening. The Race map needs fixed valleys and a true descent through the Glendalough lake district. Use original repeatable ground material at metre scale. Model the bog pools, granite outcrops, reservoir wall and tower as fixed terrain features. Place cutout vegetation in road sections, keeping the crest open. Middle-distance spruce blocks follow the lower hillside. Draw the sheep’s black heads and legs separately from their fleece so their grazing and steps remain legible beside the road. Move a near flag and low cloud on ride time. Share geometry and materials on low and release all resources with the course. Reference 01 and 06–07 show Lough Tay and inform the treatment of water and terrain. Use 08–09 for Glendalough’s actual valley and tower.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Hollywood approach, 0.14 km | Real 01, 02 and game 02 | Gorse, low granite walls and a dashed centre line lead the R756 past a dark Sitka plantation. |
| Blanket bog pools, 3.06 km | Real 03–05, 12, 13 and games 01, 03 | Tussocks break the black water of peat cuttings below round brown-purple slopes. |
| Blackface sheep bend, 6.24 km | Real 04, 10–12 and games 01, 05 | Blackface sheep graze beside a low stone wall, one stepping down toward the verge. |
| Turlough Hill turn, 8.68 km | Real 02, 05, 10–12 and games 01, 04 | A service road climbs away from the saddle to the stone embankment and pumped-storage reservoir. |
| Tonelagee and Camaderry, 10.15 km | Real 02, 10, 11, 14 and games 01, 03 | Low cloud drifts across rounded summits while a roadside tricolour strains in the wind. |
| Glendalough descent, 14.87 km | Real 06–09, 13–15 and games 04, 05 | The road drops through spruce toward the upper lake, with the round monastic tower below. |

### Monte Zoncolan (#2253)

**Rider view (#2647).** Keep a fixed chase distance and a grade-relative sightline through all six landmarks. The rider sits just off centre with the tyre above the profile. Preserve measured cadence, distance-driven wheels, resistance controls, music and the race clock. Use cached sun shadows from static village, crowd and forest meshes on fine-grained asphalt and paint. Close the forest with staggered tree rows, taper the high banks before the finish and blend the peak panorama into the sky. Check Ovaro, the 23% ramp, a cadence change and the flags with the HUD in place. See [the ride review](../../../screenshots/monte-zoncolan/2647.md).

Trace the normal Race entry to its catalogue profile and lazily loaded GLB. Model village architecture, church towers, balconies, guardrails and each gallery portal against the same rising centreline. Use original portraits and text for cycling murals. Open the terrain at the summit so the rider can see other cut road benches and the distant mountains. Preserve the tightly enclosed beech and spruce lower ramp. Keep moving cyclists, cattle heads and flag cloth bounded and release meshes, map textures and rider resources on exit. Real 01–02 guide crowd density, while 03–07 guide the exposed cuts, pasture and guardrail shapes. Use the game references for climbing sightlines, overtake spacing and crowd legibility.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Ovaro approach, 0.14 km | Real 08–12 and games 01, 05 | The street passes pale village houses with timber balconies and a Carnic bell tower. |
| Liariis forest gate, 2.15 km | Real 08, 10, 11, 15 and games 02, 04 | Past the last village walls, beech and spruce close around the narrow patched ramp. |
| Forest wall, 4.91 km | Real 03–06, 13 and games 02–04 | Painted riders’ names climb away on asphalt steeper than twenty percent, tight between trees. |
| Painted galleries, 9.70 km | Real 01, 03–06 and games 02, 03 | Three short galleries interrupt the road. Light falls across original cycling murals and the open exits. |
| Carnic high pasture, 10.91 km | Real 03–07, 13, 14 and games 01, 04 | Cows graze above a guardrail. Switchbacks cut across grassy pasture under the jagged Carnic skyline. |
| Summit race crowd, 12.18 km | Real 01–04, 13–15 and games 03, 05 | Fans and flags fill grassy banks around tents at the finish, leaving the racing line clear. |

### Yosemite Valley (#2252)

Work from the six rider views below. Extend the valley beyond the landmarks with overlapping ridges in aerial perspective. Use the sky dome for drifting, rim-lit clouds. Bake the skyline and cliff profiles from irregular sections, separating the warm granite plane from cool gullies. Carry shadows across changes of material on the floor. Lay the centre and fog lines in road coordinates to keep them on the surface through bends. Blend grit into gravel, root clumps of grasses and wildflowers just beyond it, and break up the tree line with layered groves. Protect the clearings from foreground planting.

At Swinging Bridge bring the bank into the rider’s sightline, look over the water toward the crossing and use rippled reflections in place of an extra scene pass. Align the three plunges with their rock ledges and feather the spray. Give the Northside shuttle a detailed rear and undercarriage. Let a small flock bank above the treetops. Fade slanting shafts into gaps in the forest on the approach to the clearings. Use the course sun direction and keep light away from the cyclist. Use fixed-size batches and course-local materials, with the same geography on Low. All animation samples ride time and holds at zero under reduced motion. Keep centre line, stages, HUD and controls unchanged. Check composition, surface continuity and depth against game references 03–05.

Frame the granite with two uneven rows of ponderosa pine and incense cedar behind the meadow. Keep the trunks rooted in the terrain and leave a gap towards both waterfalls. The forest should extend across most of each panorama. Use the existing tree atlas and material. Break up repeated granite streaks with a second scale of stone, shade the base and vary the falling water along the length of the drop.

At the six viewpoints, turn the camera on an arc around the bicycle and ease both ends of the turn. Keep the wheels clear of the route and the waterfall beside the rider. At the broadside views keep the eye within 3.5 m of the cyclist so the signposts, visitors and trees stay behind it. Follow the road at a constant distance with reduced motion, including the grid and finish. Check the opening, first acceleration and two-tier waterfall with the HUD visible.

Use the finished surface for wheels and contact shade, 55 mm above the Yosemite profile and 41 mm above the Winterlude profile. Both retain the original grade.

For #2646, test the shared rider on Northside Drive and the Indianapolis banking. Compute the head correction from the current baked pose on every frame. A held crank or constant bend must never accumulate the previous correction. The eyes face along the road and the helmet stays near level while the bike rocks beneath it.

Place the granite landmarks as separate, grounded masses rather than a single picture. El Capitan needs a tall near-vertical face and buttress, Half Dome a rounded crown cut by a sheer vertical plane. Shape both from their distinctive silhouettes. Place Bridalveil on the opposite wall, with a thin windblown ribbon, and Yosemite Falls in two drops separated by a shelf. Share the ride clock between their moving water, river, shuttle and local waterfall sound. Keep pine and cedar foregrounds at road scale and clear the approaches to the named views. References 01–02 are Southside Drive photographs used for roadside character. Use the normal Race catalogue, route asset and low-tier renderer, with bounded motion and teardown on exit.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Northside Drive, 0.14 km | Real 01–04, 12 and games 02, 04 | The one-way road runs through ponderosa and incense cedar, with a park shuttle beside a signed pullout. |
| El Capitan Meadow, 2.90 km | Real 04–06, 11, 12 and games 02, 03 | Split rails bound an open meadow under El Capitan’s sheer pale wall. Climbers appear as tiny flecks. |
| Bridalveil Fall, 4.82 km | Real 06, 08, 11 and games 01, 04 | Across the valley a thin white fall bends from its lip toward the trees. |
| Merced and Swinging Bridge, 6.91 km | Real 06, 10, 13, 14 and games 03, 05 | Green water and pale sand flank the bridge, below the high granite walls. |
| Yosemite Falls, 9.64 km | Real 07, 12, 13 and games 01, 05 | Keep the spray and the rock shelf clear to the left of the rider. On the right, a timber shelter on granite piers marks the trail crossing. Leave the two travel lanes unobstructed. |
| Half Dome outlook, 12.74 km | Real 03, 09, 11, 15 and games 02, 03 | The sliced face and curved crown of Half Dome glow above a meadow and shady pine foreground. |

### Winterlude, Ottawa (#2251)

Keep the chase camera behind the rider at all six stops. Ease the view around the bike toward each landmark and look forward to the lit carvings on the return lane. Use a short sightline on each 10 m radius turn and maintain the follow distance along the chord. With reduced motion, skip the landmark turns. Check both modes on the approach, apex and exit.

Bake cool deck shade into the ice vertices at each crossing. Instance clothing, blades and soft contact shade separately. Align the lowest blade corner to the ice through each push.

Model one winding, level canal corridor with two racing directions and smooth connecting turns. The class covers 17.35 km, returning through the same landmarks. Build the walls, snowbanks, stairs, bridge supports and warming huts once. A scratched ice material receives cold reflected light. Use original bare tree, skyline and sculpture textures. Place the Blender dragon on a stone plinth to the rider’s right at the start and on the return. Batch the château, timber stalls, snowy firs, arched bridge and suspended bulbs into the course. Pick out the facets in blue light against a peach sky and carry the sunset across the scratched ice. Animate the skaters’ pushes, the festival flags and light colour using the ride clock. Batch repeated trees and canal sections, reduce detail on low, and release all scene resources on exit. Pair the six views at matching chainage and stage. Record 60-second moving submitted-frame samples after warm-up.

| Rider view | References | What the rider sees |
| --- | --- | --- |
| Downtown skateway, 0.14 km | Real 01, 06, 08 and games 01, 02 | Château Laurier and the Parliament towers rise beyond bare branches and a crowd on groomed ice. |
| Pretoria Bridge, 2.26 km | Real 02–05 and game 03 | The stone lift towers, dark steel deck and truss underside span the groomed canal. |
| Warming huts, 4.12 km | Real 06–09, 13, 14 and games 02, 04 | The ice widens by timber warming huts, a BeaverTails stand and festival tents, with families gliding past. |
| Snow carving terrace, 6.32 km | Real 10, 11, 13 and games 01, 04 | A large snow bear and owl stand on white plinths above steps and the canal wall. |
| Dows Lake turn, 7.74 km | Real 06–09 and games 01, 02 | The track turns at the lake in clean winter sun. Skate scratches, snowbanks and bare maples lead into the returning lane. |
| Illuminated ice gallery, 11.29–11.34 km | Real 11, 12, 15 and games 04, 05 | A blue ice dragon stands beside the glowing timber market at sunset. |
