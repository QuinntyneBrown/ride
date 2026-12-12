# Ride a course

**Requirement:** L2-166 (L1-027). **Decisions:** ADR 0034, ADR 0035 (every catalogue map a course). **Mock:** none changes: the course is drawn
on the canvas of the race scene (`docs/mocks`, the race), whose HUD stands as it is.

A course is a map built in Blender from the class it is modelled after. This design covers building
one and drawing it; the cadence score (L2-167) and a course's place in the catalogue are not in it.

## Cinque Terre corniche

Use the stages of GCN Training’s *3 Mins On, 2 Mins Off* to lay the SP370 corniche. The corniche winds above the Ligurian Sea with a low stone parapet on the seaward shoulder. Efforts gain height and recoveries descend. Use the course renderer’s chase camera, start and finish zoom, and cyclist kit that Ibiza uses. The road and wall follow the same sampled centre line through bends. The road is laid along a coast (`tools/blender/cinqueterre.py`): it runs east with the sea always on its left, swings out round headlands and in round ravines, and climbs the hillside by a pair of hairpins on each long effort. North of it the land falls to the water in a cliff; south of it a mountain climbs away inland. The coastal palette and hillside profile come from the Cinque Terre reference photographs in `docs/worlds/cinqueterre`.

## Haleakalā summit road

Use the stages of GCN Training's *Maximum Intensity Hill Climb Efforts* to lay the summit road (`tools/blender/haleakala.py`). The road never descends: every stage climbs, the efforts most steeply, on top of a steady 5.9 %. It sets out east along the coast and climbs the volcano's flank in switchbacks, each leg a traverse across the slope. The land is one long slope fitted to the road, coloured by height from the coast's cane through green ranch land and scrub to red, brown and black cinder. The edge has no barrier, only reflector posts, and the centre line is yellow. The palette and the zones come from the reference photographs in `docs/worlds/haleakala`.

## Building a course

`tools/blender/build_course.py` (see `tools/blender/README.md`) turns `courses/<id>.json`, the
class's plan, into three files.

| Step | Rule |
| --- | --- |
| Stages | Each segment of the plan becomes a stage with the metres it starts and ends at: `duration x cadenceAim / 60 x 5`. |
| Gradient | `(level - mean level) x 1 %`, the mean weighted by metres, eased with a 28 m box filter twice. The lowest point stands 4 m above the sea. |
| Turns | Dealt feature by feature from the seed (straight, sweep, hairpin, ess), weighted by the stage's kind, rejected when the road would come within 46 m of an earlier stretch, when nothing lies ahead of it, or when it strays past 620 m and does not turn for home. Curvature is eased over 20 m, and the eased line is checked again. |
| Road | A sample every 4 m, from 80 m before the start line to 200 m past the finish. |
| Map | The road with kerbs, paint and effort chevrons; an island heightfield that holds the road's height beside it and falls to the sea; the theme's scenery; gates at the start, the finish and the foot of every effort. One mesh a material. |

**Catalogue maps (ADR 0035).** A course file with `distanceKm` and `climbingMetres` (each catalogue map's)
is built to them: the metres a turn are `distanceKm x 1000 / the plan's turns`, and every gradient is scaled by
`climbingMetres / the metres the laid road climbs`. Its `theme` names its dress in `tools/blender/themes.py`:
palette, sky and lights, land (rolling farmland, a town in the countryside, a headland over the sea, a harbour,
an alpine valley, a beachfront, a high pass), road edge, the turns' weights, the gradient a level, a rolling
wave and a col's steady climb, and its scenery. The radius the road turns for home in grows with the square root
of its length, and the land's cells with it.

| Map | Course | Length | Climbing | Theme |
| --- | --- | --- | --- | --- |
| Prairie Paceline | `prairie` | 18.4 km | 90 m | Farmland at golden hour: fenced verges, fields in strips, barns and silos, a wind farm |
| Old Town Criterium | `oldtown` | 14.2 km | 140 m | Pastel houses on both pavements, bunting, cafés, a cathedral; the real Bruges streams by World Ride |
| Cliffside Coast | `coast` | 32 km | 410 m | Guard rail over the sea, pines and gorse, cottages, a lighthouse, sea stacks |
| Neon Docklands | `docklands` | 21.6 km | 120 m | Night: lamps, brick warehouses with lit windows and neon, cranes, containers, ships, bridges |
| Dolomites | `dolomites` | 38.5 km | 860 m | Alpine valley: spruce, chalets, a chapel on the highest bend, limestone peaks |
| Vice City | `vicecity` | 24 km | 60 m | Magenta sunset: palms, art deco hotels with neon, convertibles, the beach |
| Col du Granit | `granite` | 16.1 km | 1,240 m | High pass at first light: hairpins, parapets, snow poles, larches, granite peaks |
| Sella Ronda | `sellaronda` | 11.7 km | 357 m | Four Dolomite passes circling the Sella massif in Enrosadira evening light: Campolongo, Pordoi, Sella and Gardena |

`<id>.course.json` carries `lengthMetres`, `durationSeconds`, `step`, `startIndex`, `roadHalfWidth`,
`sun` (the light's direction), `stages` (the plan's segments with `start`, `from`, `to`) and `points`
(the centre line, x, y, z in the glb's axes). A themed course adds `sky` (five colours, horizon up), `haze`,
`light` (`colour`, `intensity`) and `fill` (sky and ground), as `#rrggbb`.

## Drawing a course

All of it is in the `world` library; nothing outside it changes.

| File | Role |
| --- | --- |
| `course-worlds.ts` | Names the worlds drawn as courses and where their files are served. No Three.js. |
| `course.ts` | `parseCourse` validates the file. `Course` answers `metresAt(seconds)`, `stageAt(seconds)`, `place(metres, lane)` and `gradeAt(metres)`. No Three.js; unit-tested in `course.spec.ts`. |
| `map-renderer.ts` | `MapRenderer`, the `WorldRenderer` the loader returns. On `start` it imports `CourseRenderer` or `main`'s `ThreeWorldRenderer` by the world's id, and passes every call on. On `stream` (a real place, L2-066) while a course draws, it disposes the course, starts `main`'s renderer on the same canvas with the size and frame period it was given, and streams with it. |
| `course-renderer.ts` | `CourseRenderer`: loads the glb and the course file, builds the sky, the lights and the rider, and draws. |
| `ground-material.ts` | The `Ground` group's material (L2-166 AC13): the surface worked out from each vertex's place on the road (its UV) and a detail texture, and the lamps' light on it. `docs/course-realism.md` describes it. |
| `lamp-light-map.ts` | `lampLightMap(course, lamps)`: a grid over the map seen from above, the lamps' light on the ground and the road's height in each cell (L2-166 AC14). No Three.js; unit-tested. |
| `lamp-glow.ts` | `LampGlow`: the grid as a texture and the node that adds the lamps' light to a material; the scenery's and the riders' lit materials. |
| `wall-material.ts` | The `Walls` group's material (L2-166 AC15): brick, steel or plaster drawn from each vertex's place on its wall and the wall's kind, both in its UV. |
| `lamp-shadows.ts` | `lampShadows(lamps, metres, lane)`: the four shadows a rider throws under the lamps (L2-166 AC16). No Three.js; unit-tested. |
| `rider-shadows.ts` | `RiderShadows`: one instanced mesh that lays every rider's shadows on the road. |
| `sky-material.ts` | `skyMaterial(look, sun, detail)`: the sky worked out a pixel, with cloud, a glow, haze and, at night, stars (L2-166 AC17). |
| `window-material.ts` | The `Windows` group's material (L2-166 AC18): lintel, sill, frame, bars and a lit room or dark glass, drawn on one panel a window from its UV. |
| `fence-material.ts` | The `Fences` group's material (L2-166 AC19): posts and rails drawn on one panel a stretch of railing. |
| `halo-material.ts` | The `Halos` group's material (L2-166 AC21): four corners at a light's place, spread to face the eye, drawn as an added glow. |
| `water-material.ts` | The `Sea` group's material where the file has `sea` (L2-166 AC22): ripples, and the sky, the far shore's lights and the glint mirrored by the angle of view. |
| `rider-batch.ts` | `RiderBatch`: every rider's moving parts of a plain colour as one skinned mesh, a bone a part, so they are one draw call (L2-166 AC12). |
| `rain.ts` | `rain(strength, light)`: the rain as one mesh, each streak falling, wrapping round the camera and facing the eye in the vertex shader, lit by the lamps' grid (L2-166 AC24). |
| `course-cyclist.ts` | `CourseCyclistKit`: the course's own rider (L2-166 AC26). The body is the Blender-built mesh (`rider-body.ts`); the helmet, the shoes and the bike are lofted sections coloured by vertex, merged into one mesh but for the parts the pedalling moves. The class worlds' `world-cyclist.ts` is not used by a course. |
| `rider-body.ts` | `RiderBody`: `public/riders/rider.glb` (ADR 0036, `tools/blender/rider.py`), loaded with the course. One watertight skinned mesh at two finenesses (1,530 and 5,684 triangles) on an armature of 19 bones, and one baked clip holding a turn of the cranks seated and one out of the saddle. Gives each rider their own skeleton and their own copy of the mesh, painted in their colours. |
| `rider-turn.ts` | Where in the baked clip a crank's angle is, and which of the body's regions a vertex's marker colour names. No Three.js. |
| `rider-lean.ts` | `bendLean`: how far a rider leans for the turn the road makes over the next metres (L2-166 AC27). Pure, unit-tested. |
| `rider-finish.ts` | `vertexFinish`, `sheen`: the gloss and metal a rider's vertices carry, as the material's roughness and metalness, and the edge light the lamps add (L2-166 AC28). |
| `rider-stance.ts` | `outOfTheSaddle`: how far out of the saddle a gradient has a rider (L2-166 AC29). Pure, unit-tested. |
| `rider-look.ts` | `riderLook`: a rider's skin, hair, bike, shoes, socks and height from their race number (L2-166 AC30). Pure, unit-tested. |
| `rider-shade.ts` | `occlusion`: how shut in each vertex of a rider is by the parts about it, baked once into the vertex colours (L2-166 AC32). Pure, unit-tested. |
| `rider-shadow-shape.ts`, `shadow-silhouette.ts` | A rider's shadow in the sun: which of two pictures, how wide and which way round (pure, unit-tested), and the two pictures (L2-166 AC35). |
| `sun-glow.ts` | `SunGlow`: the sky's light in a rider's shade and the sun's rim on their edges, on a course without lamps (L2-166 AC36). |
| `surface-detail.ts` | The detail texture's texels, worked out on the device: grain, patches, cracks, stones. No Three.js; unit-tested. |
| `world-renderer-loader.ts` | Returns a `MapRenderer`. It imports neither renderer, so Three.js still loads only when a world starts. |

Resolve the local soundtrack through the same world catalogue as the scene. After the renderer starts, use WorldMusicPlayer at half volume under ride sound. Preserve the dedicated tracks and distance cues for Ghent, Lee Valley, Yosemite, Valais and Blue Mountains. Only load audio when enabled and visible. Release the player with the race directive.

On the courses listed in L2-166 AC9, override the default start and finish zoom. Follow at 4.25 m on the road and 4.7 m on the oval, closing by 0.15 m at the lines. Retain the 1.8 m eye height, grade and restrained bank roll. Move the Sa Calobra camera from 5.5 m to 6.9 m behind the rider to clear the route panel. Preserve its 2.1 m height, unshifted horizon, 60 degree lens and 24 m look-ahead. Remove the lateral sway there under reduced motion. Keep the elevated views on the Coney Island boardwalk, Copacabana and Copenhagen. Use the standard 19% vertical lens shift on all three paths. Follow at 5 m, 4.4 m and 4.4 m respectively. On the Tidal Basin loop, Wabash and the sacbé, ease back as the camera tilts up or rises over the cenote. With reduced motion keep the lateral sightline and omit the vertical movement and extra pullback. Keep a constant following distance under reduced motion. Retain the course eye heights from Cornish Harbour through Mount Etna. On Cypress Mountain preserve the view across the valley at both overlooks and ease back 1.2 m from 4.4 m as the camera rises 0.52 m. Suppress both changes with reduced motion. With the standard lens shift, follow at 5.35 m on Dubai Marina, 5.1 m on Edinburgh Fringe, 5.55 m on Engadin Lakes and 5.2 m on Mount Etna. From Fenland through Gardena retain the elevated road view. Follow at 4.65 m on the Fens and 4.85 m on Fish Hill, Furka, Galibier and Gardena. On Fuji leave room beneath the header for the summit at Fifth Station with a 62 degree lens, 11% vertical shift and a 5.4 m following distance. In Ghent follow at 5.4 m and keep the wider lens and short look-ahead to follow both banks. Check the contact point on each quarter of the oval and through the Madison change. On Independence Pass check the river bend, Twin Lakes and the summit sign. Interpolate the following distance along an arc around the rider when turning towards the lakes or Manx landmarks to avoid moving through the rider on the way back to the road. Suppress the camera lift and pullback under reduced motion. On Hardknott limit the upward tilt as the road pitches steeply. Keep the shoulders between the panels by shortening the look-ahead to 7.5 m. At the dam crest check the same clearance while looking towards the intake towers. At Havana and Hoover Dam retain the long views across the water with room beneath the tyres. From Jaipur to Lake Louise retain the wide street and desert lenses and give the bike room beneath the rear tyre. Keep the standard chase in reduced motion without turns or lifts towards landmarks. Use the standard 19% lens shift. Turn around the rider on an arc and ease back to the normal direction as a landmark falls behind. For the two Kilauea crater panoramas retain the full side view and follow at 8.5 m as the eye rises 3.7 m to clear the rim. At the first crater overlook frame a plume between Power and the standings. Check the projected centre of its glow with the camera used to draw that frame. Pull back in proportion to the lift of the sightline for high facades and rock formations. Check the return to the road at Hawa Mahal, Woodford Square, the beer tents and the canoe dock. Apply the same wheel clearance and reduced-motion chase from Alto de Letras to Calgary Stampede. Check the lighthouse, Sella bends, Hyde Park boats, chalk cliffs, Lombard switchbacks, umbrella crossing, racing circuit, Fairy Pools, water fight, beachwalk and chuckwagon track. Turn around the rider as the landmark comes into view. On Seven Sisters compensate for the extra road length on the downs by holding the horizontal distance to the rider. At the Serpentine, Fairy Pools, Khao San Road and the chuckwagon track, hold the side view until the bike draws level with the subject. Place the boat and falls at least 115 px to the right of the rider on the tablet so the jersey does not obscure them. Ease back toward the road as the subject falls behind. In reduced motion follow the road at a constant distance. Check the cobbled approach to Charles Bridge, the crest at La Redoute, the Colosseum arcades, the parade floats and the pier. Keep the cyclist and contact patch visible as the camera returns to the road. At Zahara, frame the top of the keep and the back wheel between the race bar and the route at 3,420 m. In Rio the nearest costumes stand 6.6 m from the centre with up to 0.35 m of variation and a 3.15 m span. Limit the camera’s sideways travel to 4.5 m, including the return from the float. Check the approach to Cathedral Square, the opposing road train, the steepest part of Ffordd Pen Llech and the return to the park gate. Keep the cyclist visible below the bridge railings and headlands. Centre the chase on the bike lane, 2.65 m right on Overseas Highway, 1.48 m right on The Palouse and 1.45 m left on Outback Highway. Keep the shoulders clear of the panels even when a course starts away from the centre line. Keep the wheel clear below the city skyline on Mont Royal and at the Hollywood Sign. Retain the change in eye height that reveals the lagoon on Okinawa. The Alfama facades stand 5.7 m off the centre line. The railings reach in to about 5 m. Keep the eye within 4.9 m of the centre line at both terraces. Keep the grade in the view on mountain roads and ease back as the camera rises over the Tagus and the Urubamba. Use a 65 degree lens and a 13% shift so the tallest landmarks retain sky above them. Derive the following distance from the camera height and the rise of the target 14 m ahead. Keep the timing of each view and turn around the cyclist. Check all six landmarks on each route and the return to the road. The test probe projects the contact point 0.5 m behind the rider origin and compares it with the route panel at the start, on the road and at the finish.

Orient each shadow plane with course heading, pitch and bank. Turn it away from the sun about the local road normal. Position its centre along that plane so the silhouette neither sinks into the boards nor floats over the downhill side. The cyclist’s additional bend lean never rotates the road.

Use the same interval on every race course. The current segment supplies the cadence aim. The resistance control supplies target resistance, including any rider adjustment. Neither replaces the bike readings. Keep the callout between the two panels on tablets, even when the race bar wraps. Check the 80 to 85 rpm transition on both Adelaide Hills and Aguascalientes Velodrome. The two warm-ups differ in duration and target resistance.

Feed measured cadence from the race store into the scene driver on every map. Retain its distance fallback only when cadence is unavailable. Sample the left ankle in the loaded rider rig over a complete stroke and on a stationary crank. Keep the wheels tied to distance and the reduced-motion pose at zero.

Both rider loaders split the same baked turn (ADR 0036, L2-166 AC29). Select keys 0–30 and 31–61 with cut points halfway between neighbouring frames. A key stored just below frame 31 belongs to the standing stroke. Keep the ankle within 4 mm of its pedal target at each full pose. Check the standing stroke on the upper Alpe climb and cadence changes on Caribana Parade.

**Jersey fabric & bike equipment detail (#2651).** `caribana-cyclists.ts` optionally loads two small seamless WebP maps (`riders/jersey-weave.webp` and `riders/bike-carbon.webp`) on demand alongside `riders/rider.glb`. The jersey weave multiplies onto `kitTexture` so each rider keeps their assigned jersey colour, trim and race number while gaining breathable micro-mesh grain; the carbon weave dresses the static bike frame material without adding draw calls or altering tube geometry, hand-to-hood contact, foot-to-pedal contact or cadence-driven pedalling. Both textures dispose with `CourseCyclistKit`.

**The field.** On a race's first frame `makeField` makes every rider (the first twelve) and draws them once, before
the frame the rider sees (L2-166 AC25).

**Warm.** Once the programs have compiled, every chunk is drawn once (`warm`), so its geometry is on the GPU before
the ride's first frame and a chunk coming into view later costs nothing.

**Start.** `WebGPURenderer` with its WebGL2 fallback (ADR 0021), then the course file and the glb
together. A failure of either resolves `false`, and `WorldScene` emits `unavailable` as it does for
`main`'s renderer. The scene is compiled (`compileAsync`) and drawn once at the start line before
`start` resolves, so the ride's first frame compiles nothing.

**A frame.** In a class, `metres = course.metresAt(frame.time x course seconds / plan seconds)`; in a
race (the frame carries `riders`), `metres = frame.s`, the metres ridden. The rider is
placed at `place(metres)` with the road's heading and slope. The standard camera follows 4.45 m
back and 1.8 m up, looking 14 m ahead along the centre line. The grid and finish bring it 0.2 m
closer unless reduced motion is enabled. The 19% lens shift leaves the wheels visible above the
route panel. L2-166 AC9 covers course-specific settings. The sky dome and the sun's
light ride with the camera. Other riders come from `ridersOnRoad` (as `main`'s) and are stood at
`metres + gap` on their lanes.

**Look.** `courseLook(file)` gives the sky's bands, the haze (the fog and the background), the sun's colour and
intensity and the hemisphere fill; each part a file does not name, or names wrongly, is the sunset's. The glowing
meshes are unlit and drawn past the tone mapping; at the tiers that have it, a bloom pass over the scene
(`RenderPipeline`, `BloomNode`) lets them glow.

**The map's meshes.** The glb holds a few groups, each coloured by vertex and drawn with one cheap material (no
texture, no PBR, shaded flat): `Land`, `Solid`, `Leaves`, `Glow`, `Beams` and `Confetti`, cut into chunks along the
road (`Solid_012`), and `Sea`, `Sun`, `Conillera`, `StartRed` and `StartGreen` whole. What stands on the ground is
darker at its foot, baked into its colours. A mesh named for no group is drawn as the loader made it.

**What a frame draws.** Every few frames, and at once when the camera has jumped, each chunk is shown or hidden by
its distance from the camera, by group: the land to 950 m, solid scenery to 250 m, glow to 400 m, beams to 460 m,
leaves to 210 m, confetti to 300 m; the haze (200 m to 1500 m) covers the rest. No more than the four nearest riders
are drawn. A rider's body is one skinned mesh in two draws (the kit's texture, and what is coloured by vertex:
`rider-body.ts`); their bike's still parts are one vertex-coloured mesh (`course-cyclist.ts`), and the shoes, cranks
and pedals of all riders are drawn as one (`rider-batch.ts`): some 6 draw calls a rider. The pedalling is a baked
clip played from the crank's angle (ADR 0036): no kinematics are worked out in a frame. Where the course supplies a street lamp layout, `rider-shadows.ts` follows those lamps.
Otherwise project the player through `SunShadow` along the course’s directional light, including at night
on Sixth Street and Blackpool. At night keep the authored bearing and raise the light to at least 1.1 m for each horizontal metre. This limits the shadow of a seated rider to 1.5 m. Use the ambient fill without daylight contrast enhancement. Reuse the moving figure and road strip at the selected detail level.
Keep bike lights tied to night, leave the ghost unlit by shadows and reserve the static silhouettes for opponents.

**Tiers.** Cheapest first: 0.75, 1, 1.5 device pixels a CSS pixel, then 1.5 and 2 with bloom. The ride opens on 1
with no bloom (L2-111 AC3's rule). Every 90 frames the average frame time is compared with the display's period:
within 1.1 of it, the tier steps up; over 1.6, it steps down and never steps up again.

**Budget (L2-166 AC12).** The worst frame within 120,000 triangles and 140 draw calls, the map's file within 3 MB
gzipped. `docs/screenshots/courses/README.md` gives each map's numbers. It is a budget, not a frame rate measured on
a tablet.

**Ground (L2-166 AC13).** `courseLamps(file)` reads the file's `lamps`, or null for none or a malformed one. The
`Ground` group is drawn to 420 m with `groundMaterial(roadHalfWidth, lamps)`; its normals are worked out when the map
loads. `tools/course-bench` times a course's frames in the real app; `docs/course-realism.md` gives the method and
each technique.

**Wet ground (L2-166 AC20).** `courseWet(file)` reads the file's `wet`. The ground's material mirrors the lamps and
the sky in its water as seen from an eye in the road's own measure, which `aim` sets each frame.

**Coloured lights (L2-166 AC23).** `courseLights(file)` reads the file's `lights`; `colourLightMap` makes their grid;
`LampGlow` adds it to the lamps' light and hands it to the ground's material.

**Lamplight (L2-166 AC14).** Where the file has `lamps`, `Solid`, `Land` and `Leaves` are drawn with
`LampGlow.scenery`, and each rider's lit materials are swapped for `LampGlow.rider` copies when the rider is made
(kept in a map by their source, so riders share them).

**Dispose.** Every geometry and material of the glb, the ground's detail texture, the lamps' grid and the riders'
lamplit materials, the sky, the lights, the cyclist kit and each
rider's materials, and the renderer.

## Tests

- `course.spec.ts`, `course-worlds.spec.ts`: the rules above, case by case.
- `e2e/race-course.spec.ts`: a race on a map whose world is `ibiza` loads `courses/ibiza.glb`, shows
  the renderer's tag, and its picture changes as the clock runs; Prairie Paceline and Vice City load their own
  courses (`prairie`, `vicecity`).
- `e2e/race-scenery.spec.ts`: Old Town's course hands over to World Ride to stream the real Bruges.
- World Ride's own specs race `worldRideMap`, a test-only map on Amsterdam, which `main` still draws.

## Films

`tools/blender/render_film.py <world>...` builds each course and renders its 20-second film to `blender/<id>.mp4`
with EEVEE (1280 x 720, 30 fps): four seconds of aerial over the turns and hills, then a drone 11 to 16 m behind
the rider and three bots out of the start, up the 300 m with the most turning and climbing, and into the finish
under the arch. At night the street lamps get point lights for the film only.

## Not yet

- The cadence score (L2-167), a course as a class, and a race's resistance set from the rider's
  place on the course.
- Quality tiers, the Graphics API setting and the probe's report on a course.
- Draco compression of the glb; saving a course for offline (L2-165).
