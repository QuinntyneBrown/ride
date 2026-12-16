# Yosemite Valley · Northside Drive

The race covers 13.15 km and 18 m of climbing in the same 18 stages of *Full Effort VO2 Max Intervals*. The scenery follows the 3,359 original centre-line samples. The six views show the [original course](https://github.com/QuinntyneBrown/ride/commit/59bc3191cda19095548da990b7464d0f8631e9a1) and the finished course at the same stations on High at 1600 × 900 with WebGL 2 and the HUD hidden. Rider kit and ride time vary. The [previous version of the PR](https://github.com/QuinntyneBrown/ride/tree/3c2f6f324909ebd661cce76b441d4c2e6963a054/docs/worlds/yosemite/scenery) has the intermediate views.

| Station | Original course | Finished course |
| --- | --- | --- |
| Northside Drive · 140 m | ![Original road](../../../worlds/yosemite/scenery/before-140.jpg) | ![Light through the pines and the park shuttle](../../../worlds/yosemite/scenery/after-140.jpg) |
| El Capitan · 2.90 km | ![Original wall](../../../worlds/yosemite/scenery/before-2900.jpg) | ![Sunlit Nose, split rails and poppies](../../../worlds/yosemite/scenery/after-2900.jpg) |
| Bridalveil Fall · 4.82 km | ![Original ribbon](../../../worlds/yosemite/scenery/before-4820.jpg) | ![Water leaves the lip above a signed pullout](../../../worlds/yosemite/scenery/after-4820.jpg) |
| Merced River · 6.91 km | ![Original river approach](../../../worlds/yosemite/scenery/before-6910.jpg) | ![Swinging Bridge over the Merced](../../../worlds/yosemite/scenery/after-6910.jpg) |
| Yosemite Falls · 9.64 km | ![Original waterfall](../../../worlds/yosemite/scenery/before-9640.jpg) | ![A cascade joins two drops](../../../worlds/yosemite/scenery/after-9640.jpg) |
| Half Dome · 12.74 km | ![Original crown](../../../worlds/yosemite/scenery/before-12740.jpg) | ![Warm crown and shaded granite](../../../worlds/yosemite/scenery/after-12740.jpg) |

## Ten passes

| Pass | Change | What to check from the bike |
| --- | --- | --- |
| 1 | Build two continuous ridges around the course and grade the sky in alpine light. | The horizon behind the open meadows has depth in both directions. |
| 2 | Trace the two granite profiles separately and bake an exposure value into each facet. | The shadow alongside the Nose and the warm crown of Half Dome remain distinct. |
| 3 | Layer conifers behind the foreground trunks and project the canopy onto road and shoulder. | Pools of shade stay fixed when the rider turns. |
| 4 | Draw double yellow paint, pale edges and wear in road coordinates. | The wheel tracks follow the bend and paint stays flush on grades. |
| 5 | Plant bounded patches using the local Napa flower and Sella Ronda grass textures. | Orange poppies appear among the split rails. Staggered patches pass beside both wheels. |
| 6 | Cut the Merced bank, build the truss and turn the camera across the water. | The timber deck reaches both banks. The rider stays clear of the lower HUD. |
| 7 | Project the wooded bank onto the river and layer moving ripples over pier shade. | The reflected canopy breaks up in the current without a second camera. |
| 8 | Model the stone lips, stepped channel, falling sheets and drifting mist together. | The two drops connect across the rock shelf and Bridalveil bends in the wind. |
| 9 | Register the turning wheels with the bodywork, shade the chassis and label all six stops. | The shuttle reads correctly during an overtake. Bridalveil and Yosemite Falls have separate signs. |
| 10 | Bank ravens in the clearings and scatter sunlight through the grove. | The birds turn and shafts brighten on ride time. Pause and reduced motion hold them. |

## Trail crossings

| Location | Rider view |
| --- | --- |
| Lower Yosemite Fall, 9.652 km | ![Crossing in front of the stone piers and timber trusses of Stop 6](../../../worlds/yosemite/scenery/after-9652.jpg) |
| Eastern meadow, 13.13 km | ![Parallel paved path with a yellow stripe and wooden posts beside the run-out](../../../worlds/yosemite/scenery/after-13130.jpg) |

The shelter uses separate shingle and soffit surfaces to keep the roof visible as the bike passes underneath the eaves. The separate path follows the grade of the last bend. [Reference photographs and field notes](../../../worlds/yosemite/SOURCES.md#northside-drive-field-references) cover the crossing, shelter and rail details.

## Reference comparison

Of the views below, Yosemite has the stronger sense of place. The cliffs have distinct silhouettes, the route stays legible through deep shade, and the river carries the colour of the trees down to the road. Zwift still has the edge on individual branches seen up close. This judgement covers three [Zwift references](../../../worlds/yosemite/SOURCES.md) from the course brief.

- [Watopia road](../../../worlds/yosemite/game-03.jpg) pairs a strong centre line with an alpine horizon. At El Capitan, cracks and fading paint extend to the tyre, and the separate silhouette of the Nose remains visible above the forest.
- [Coastal forest](../../../worlds/yosemite/game-04.jpg) sets a high bar for bark and road shade. Northside adds a continuous transition across paint, gravel and planted verges, with light shafts between the trunks. The closest trees still use intersecting planes, which can show at grazing angles.
- [Bridge and waterfall](../../../worlds/yosemite/game-05.jpg) frames a deep gorge with a timber crossing. Here the side view exposes the full crossing, reflected tree line and pier shadows. The separate falls have individual profiles, spray and a wind response. The reflection approximates the bank and omits moving objects.

## Ride checks

The timing results below apply to [the build before the trail additions](https://github.com/QuinntyneBrown/ride/commit/ae7dcbb2df40495f4daff95d4284c984e5f26018). The current scene weighs 2,163,840 bytes. It preserves every route point and stage. All eight views were checked on both Low and High in WebGL 2.

Two 60-second rides in production Chromium used a simulated bike at 90 rpm, Low at 1024 × 768, WebGL 2 through Metal and 4× CPU throttling. Each sample starts after nine seconds of riding. Intervals measure successive renderer reports after drawing a frame. The GPU runs at native speed, so a physical tablet can give different results.

| Section | Frames submitted | 95th percentile interval | Longest interval | Peak draw calls | Peak triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Northside Drive · 128–951 m | 3,600 | 17.9 ms | 20.4 ms | 73 | 68,317 |
| Yosemite Falls · 9,626–10,449 m | 3,600 | 17.9 ms | 20.6 ms | 60 | 71,835 |

That earlier build was also checked on Low with the race HUD visible. El Capitan and the Merced crossing were checked on Medium with WebGPU.

## Rebuild

From the repository root with Blender and the frontend dependencies installed, run

```sh
blender --background --factory-startup --python-exit-code 1 --python tools/blender/build_course.py -- tools/blender/courses/yosemite.json
```

The build also seats the granite and ferns on the finished terrain. Keep the cliff cross-sections in `tools/blender/yosemite.py` and the signed waterfall offsets in `frontend/projects/world/src/yosemite-falls.ts` together when moving a ledge. The app loads the model, materials and animations on entering the course.
