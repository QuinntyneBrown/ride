# Valais in summer

The [station road](../../../specs/L2.md#valais-ski-stations-2238) uses the same [six rider viewpoints](../../../detailed-designs/race/render-the-race-world/README.md#valais-ski-stations-2238). This is an impression of a ride between resorts. The road does not trace a particular edition of the Tour des Stations.

Given the rider starts on a summer morning, the white lines on both sides of the tarmac remain visible past patches of grass and wildflowers. The blue sky must reach the top of the frame over the lift. As the rider turns, the mountains stay fixed on the horizon.

Given the rider passes through Grimentz and the village junction, the red geraniums should stand out against the dark timber. The yellow postal bus should approach in the other lane with a single white church tower above the village.

## What to look for from the bike

I spent 22 minutes and 33 seconds comparing web images, galleries and plans with the [existing references](../README.md). The search ran from 23:44:25 to 00:06:58 UTC on 13–14 December 2026. These sources informed the new geometry and artwork. No new web photographs are distributed in the game.

| Station | Visual cues and references |
| --- | --- |
| [Meadow at 140 m](after-140.jpg) | The climb out of [Verbier](https://verbier4vallees.ch/en/experiences-in-verbier/events/tour-des-stations_event_1212) sits under a fixed skyline. White daisies and the tall magenta flowers of [fireweed](https://www.infoflora.ch/fr/flore/epilobium-angustifolium.html) alternate on the verges. |
| [Grimentz at 2,350 m](after-2350.jpg) | The [building inventory](https://www.anniviers.org/data/documents/2_Administration/Services/Amenagement/Inventaires/Grimentz-Photos_compressed.pdf#page=140) and [Walser Museum](https://www.walsermuseum.ch/arbeit/bauen/chooruspichaer-211) informed the round stone discs under the timber stores. The gallery planters draw on the [Geranium Trail](https://www.valdanniviers.ch/en/P114460/things-to-see-and-do/the-geranium-trail). |
| [Summer lift at 4,650 m](after-4650.jpg) | The meadows follow the [Bisse du Levron](https://verbier4vallees.ch/en/experiences-in-verbier/hiking/bisse-du-levron). The empty blue chairs borrow their silhouette from [Grimentz–Zinal](https://www.skiresort.info/ski-resort/grimentz-zinal/ski-lifts/l107679/) and their spacing from the [D-Line reference](https://www.doppelmayr.com/wp-content/uploads/2022/11/D-Line_EN.pdf#page=53). |
| [Grazing at 6,730 m](after-6730.jpg) | The open fence line keeps the [Hérens cow](https://www.valdherens.ch/en/the-cows-of-herens-fp48720), her bell and calf visible through the bend. The timber trough stands opposite. |
| [Junction at 8,920 m](after-8920.jpg) | The original vintage coach gets a readable 452 destination panel inspired by the [Grimentz service](https://www.postauto.ch/-/media/postauto/fahrplan-und-netz/liniennetz/dokumente/wallis/liniennetz-sierre-et-val-d-anniviers.pdf?vs=3#page=1). The [Suisse Rando guide](https://www.schweizer-wanderwege.ch/fr/savoir/signalisation/les-panneaux-indicateurs) explains the plain yellow and mountain trail arrows. Behind them stands a single tower inspired by [St-Théodule](https://www.anniviers.org/data/documents/2_Administration/Services/Amenagement/Inventaires/Grimentz-Photos_compressed.pdf#page=1). |
| [Rhône at 11,760 m](after-11760.jpg) | The parapet follows the [Twingi restoration photographs](https://www.ivs.admin.ch/fr/exemple-de-remise-en-etat-route-de-binn-gorge-de-twingi-vs). The stepped trellises take cues from the [Bisse de Clavau](https://www.valais.ch/en/explore/activities/hiking/bisses/bisse-de-clavau) and [Brûlefer](https://swisswinevalais.ch/en/experience/activities/guerite-brulefer/). |

## Comparing builds

Use the six distances above at 1,600 × 900 and ride time 30 s with an empty pack. The paired JPEGs use the High WebGL2 chase camera. Each earlier frame comes from [the previous PR head](https://github.com/QuinntyneBrown/ride/commit/8d7a91f894f59c7bd81ec47917436792c0f3acfd). The catalogue uses 768 × 576 captures of the meadow and junction in the orange kit.

Rebuild from the repository root with `blender --background --factory-startup --python-exit-code 1 --python tools/blender/build_course.py -- tools/blender/courses/valais.json`. The [course source](../../../../tools/blender/valais.py) defines the buildings, verges and lift. The [paint module](../../../../frontend/projects/world/src/valais-paint.ts) draws the plant and sign atlases locally.
