# Col du Tourmalet, Hautes-Pyrénées

## Rider acceptance criteria

- Given the route set to Low, when the rider reaches 4,320 m, then the verge and the slope beyond the flock read as green summer pasture.
- At 6,650 m, bright telescope domes and a mast rise above the rock on the left.
- At 8,640 m, the outer bend has open sky at top right all the way across. No folded bank cuts overhead.
- At the opening village, the blue gondola and shaded café terraces are visible. At the pass an elevated rider sculpture and a 2,115 m summit marker stand out above the crowd.
- Keep the moving chair, waving flag, roadside runner and their existing pause behavior. Preserve the course alignment and elevation data.

## Six rider views

The left column is the [previous branch tip](https://github.com/QuinntyneBrown/ride/commit/ca71efbb2325b191c57efabfbb05196149c1c69e). Both sets were captured at 1,600 × 900 on High using the same rider, 30 s clock, speed and distance. The lift, pasture and summit views have new focal points. The catalogue uses the opening street and the summit, rendered separately at 768 × 576 in the orange jersey.

| Position | Previous | Revised |
| --- | --- | --- |
| **140 m** · Avenue du Tourmalet and the blue cabin | ![Previous rider view at 140 m](./before-140.jpg) | ![New rider view at 140 m](./after-140.jpg) |
| **2,170 m** · Supporters on the lower ramp | ![Previous rider view at 2170 m](./before-2170.jpg) | ![New rider view at 2170 m](./after-2170.jpg) |
| **4,320 m** · Summer flocks and D918 marker | ![Previous rider view at 4320 m](./before-4320.jpg) | ![New rider view at 4320 m](./after-4320.jpg) |
| **6,650 m** · Pic du Midi observatory | ![Previous rider view at 6650 m](./before-6650.jpg) | ![New rider view at 6650 m](./after-6650.jpg) |
| **8,640 m** · Chalk and crowd barriers on the hairpin | ![Previous rider view at 8640 m](./before-8640.jpg) | ![New rider view at 8640 m](./after-8640.jpg) |
| **10,220 m** · The silver cyclist opposite the Maison du Tourmalet | ![Previous rider view at 10220 m](./before-10220.jpg) | ![New rider view at 10220 m](./after-10220.jpg) |

## References used in the scene

The workout compresses the ascent into 10.4 km and finishes at 2,115 m. [The local cycling guide](https://www.tourmaletpicdumidi.com/activites-loisirs/velo-dans-les-pyrenees/monter-le-col-du-tourmalet/) describes the longer real road. The route retains its original timing, resistance, elevation profile, stage boundaries and controls. The scenery reuses the course’s existing artwork. The additional models and graphics are original. Online photographs informed the design.

| Rider position | Photo study and interpretation |
| --- | --- |
| La Mongie · 140 m | [The town’s summer terraces](https://www.ville-bagneresdebigorre.fr/la-mongie-et-les-hameaux), [La Voie Lactée](https://www.thevenot-architecte.com/projets-romain-thevenot-architecte-site-map/item/49-renovation-et-extension-de-l-hotel-la-voie-lactee-dans-les-pyrenees-la-mongie.html) and [the timber and stone residences](https://www.meretgolf.com/mon-sejour/112-residence-vacances-la-mongie-pic-du-midi.html) informed the street. The blue and white cabin sits on its own pair of ropes, following [the Taoulet photo survey](https://forum.stationsdeski.net/t2310-telepherique-tph45-taoulet-pic-du-midi) and [the cableway operator](https://picdumidi.com/fr/comment-venir). |
| Lower ramp · 2,170 m | [RTVE’s roadside photos](https://www.rtve.es/deportes/20210715/aficion-vasca-vuelve-pirineos-tourmalet-luz-ardiden/2130282.shtml) informed the banks of orange shirts. [The Basque government drawing](https://www.euskadi.eus/gobierno-vasco/contenidos/informacion/himo_ikurrina/es_461/ikurrina_especi_tecnicas.html) sets the red field, green saltire, white cross and band widths. |
| Pasture · 4,320 m | [Val d’Arizes](https://www.tourmaletpicdumidi.com/itineraires-touristiques/le-val-darizes-2/) and [the Taoulet walk](https://www.decathlon-outdoor.com/fr-fr/explore/france/au-dessus-de-la-mongie-et-vue-sur-le-pic-du-midi-66ae7f5fb3b87) show the stone shelter and open slopes. Use [the climbing photos](https://www.guide-toulouse-pyrenees.com/en/experiences/sport/article-cycling-the-col-du-tourmalet-108.html) for roadside marker proportions. Distances on game signs follow the workout. |
| Pic du Midi · 6,650 m | [The UNESCO site inventory](https://whc.unesco.org/fr/listesindicatives/6622/) places [the tall Bernard Lyot cylinder](https://tbl.omp.eu/le-telescope-bernard-lyot/) west of the transmitter. [The observatory](https://www.omp.eu/missions/appui-a-la-recherche/observatoire-du-pic-du-midi/) shows the unequal domes. A shorter mast fits the rider’s view above [the cloud layer](https://www.escapetothepyrenees.com/post/rise-above-the-clouds). |
| Painted hairpin · 8,640 m | [Cycling Weekly](https://www.cyclingweekly.com/news/racing/tour-de-france/icons-of-cycling-the-col-du-tourmalet-178840), [Cyclingnews](https://www.cyclingnews.com/features/day-on-the-tourmalet-high-altitude-atmosphere-for-tour-de-france-femmes/) and [La Nouvelle République des Pyrénées](https://www.nrpyrenees.fr/2023/07/06/quand-chez-tonton-enflamme-le-tourmalet-11324030.php) show chalk, flags, roadside groups and white camping vans gathered at the bends. |
| Pass · 10,220 m | The static silver cyclist and marker draw on [the annual ascent](https://www.tourmaletpicdumidi.com/temps-fort/la-montee-du-geant/) and [the pass guide](https://www.pyrenees-trip.com/incontournables/col-du-tourmalet/). [The Maison du Tourmalet engineering study](https://www.terrellgroup.net/maison-tourmalet/) informed the curved masonry and the metal dome. |

## Rebuilding and checking the route

From the repository root, use `blender --background --factory-startup --threads 1 --python-exit-code 1 --python tools/blender/build_course.py -- tools/blender/courses/tourmalet.json`. The [route builder](../../../../tools/blender/tourmalet.py) creates one outer terrain grid with short grade-following shoulders. [Street and spectator geometry](../../../../tools/blender/tourmalet_landmarks.py) shares the batched colour and atlas materials. The runtime [inks and signs](../../../../frontend/projects/world/src/tourmalet-paint.ts) reuse the existing course sheets and sample the ride’s own profile.

From `frontend`, run `npx playwright test race-world-tourmalet race-world-previews --grep Tourmalet --workers=1`. Check clock and pause behavior, the meadow, the domes, clearance at the hairpin, the blue cabin, the fans, catalogue framing and an offline finish.
