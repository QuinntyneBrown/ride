# The Harlech hill climb

The climb here is a closed event in a workout. The ride links recognisable details from different parts of Harlech and compresses the approaches. Its grade comes from the existing course. The original 14.267 km distance, rider positions and workout stages give us six repeatable views.

Each pair uses the same rider, 30 km/h, 30 seconds of ride time, crank phase 1.2, High WebGL 2 and a 1600 × 900 capture without the HUD. The originals show [the earlier revision](https://github.com/QuinntyneBrown/ride/commit/c356fb585b8a8370805400759cdac8e1cd25655d). The revised views include changes to the camera. The mocks put the HUD back over those views.

| Race mock | Original | Revised |
| --- | --- | --- |
| [morfa, 80 m](../../../mocks/pages/race/penllech-morfa.html) | [Before](before-80.jpg) | [After](after-80.jpg) |
| [terrace, 3,420 m](../../../mocks/pages/race/penllech-terrace.html) | [Before](before-3420.jpg) | [After](after-3420.jpg) |
| [foot, 10,860 m](../../../mocks/pages/race/penllech-foot.html) | [Before](before-10860.jpg) | [After](after-10860.jpg) |
| [wall, 11,120 m](../../../mocks/pages/race/penllech-wall.html) | [Before](before-11120.jpg) | [After](after-11120.jpg) |
| [hairpin, 11,200 m](../../../mocks/pages/race/penllech-hairpin.html) | [Before](before-11200.jpg) | [After](after-11200.jpg) |
| [castle, 13,680 m](../../../mocks/pages/race/penllech-castle.html) | [Before](before-13680.jpg) | [After](after-13680.jpg) |

## From the coast to the castle

These images guided the new modelling. No reference photographs ship in the game.

### Morfa Harlech

[The low crossing](<https://www.geograph.org.uk/photo/7572773>) and [the view down to Harlech station](<https://www.geograph.org.uk/photo/6290124>) put the line on the flat land under the town. The [yellow cab at Tywyn](<https://www.bahnbilder.de/bild/grossbritannien~triebzuege~class-158/1442567/transport-for-wales--trafnidiaeth-cymru.html>) and [side view of a Welsh train](<https://www.heritagefund.org.uk/news/boosting-biodiversity-welsh-railway-stations>) give the two carriages their dark window band, red doors and bright ends. Beyond the sheep, use the [windblown grass](<https://www.bighouseonthehill.co.uk/journal/2023/5/22/harlech-beach-and-town>) and [wet hollows among the dunes](<https://first-nature.com/waleswildlife/n-nnr-morfaharlech.php>) to break up the shoreline. [Bramble Bank](<https://www.sykescottages.co.uk/cottage/Mid-Wales-Cardigan-Bay-Llandanwg/Bramble-Bank-1090879.html>) gives a sense of the pasture near the coast.

### Stryd Fawr

[The high street](<https://www.geograph.org.uk/photo/4557792>) puts a red post box below the projecting tea sign. [Painted fronts](<https://www.geograph.org.uk/photo/4557665>) interrupt the stone terraces. Look for the [bicycle with two baskets of flowers](<https://www.castleviewpark.co.uk/visit-harlech/>) outside the ice cream shop, the low railings and the white sashes under slate roofs.

### The lower lane

[The ascent from below](<https://www.motorpasion.com/otros/calle-mayor-pendiente-mundo-esta-gales-ha-ganado-record-guinness-coches-pueden-ella>) has a no-entry disc at the bottom. [The gradient warning](<https://www.visitharlech.wales/steepest-street>) faces descending traffic. This game puts a marshal by the foot of the lane and draws on the [organised hill climb](https://www.britishcycling.org.uk/events/details/199739/Dringfa-Ffordd-Pen-Llech---Harlech-Hell-Climb---sponsored-by-Woodlands-Caravan-ParkCastle-Cottage--presented-by-Welsh-Cycling) for the temporary closure.

### The 37.45% ramp

[Race day](<https://www.bikeradar.com/features/routes-and-rides/7-of-the-steepest-uk-climbs-ranked>) puts the rider between a high stone bank with green and white pennants and a crowd at arm’s length. [Cycling Weekly](<https://www.cyclingweekly.com/news/racing/british-racing/brutal-hill-climb-wales-held-newly-crowned-steepest-street-world-434349>) shows the chalk and the scale of the spectators. The [cottage front](<https://news.sky.com/story/has-wales-got-the-worlds-steepest-street-11606925>) and [Ty’r Felin](<https://britishlistedbuildings.co.uk/300025506-tyr-felin-harlech>) give the steep lane its contrasting door colours, white frames and deep roofs. The race course adds red to the pennants for contrast against the ivy. The sills and the fence line reveal the slope even when following the rider uphill.

### The left turn

[From above](<https://www.geograph.org.uk/photo/7572748>) the road curves between grass margins. [The reverse angle](<https://www.geograph.org.uk/photo/105618>) helps locate the lamp and trees. [Wet tarmac and lilac flowers](<https://www.countrylife.co.uk/news/country-life-today-1000-year-old-road-wales-thats-just-named-worlds-steepest-street-199652>) give the turn a cooler palette than the race crowd below it.

### Castell Harlech

[The playground](<https://www.sykescottages.co.uk/cottage/Mid-Wales-Cardigan-Bay-Harlech/Hafod-Y-Bryn-1149503.html>) gives the foreground its timber supports and tyre swings. From there the [light rail and braced deck](<https://dda-engineers.co.uk/project/harlech-castle-footbridge>) lead to the [lower entrance](<https://www.strollingguides.co.uk/books/gwynedd/places/harlech.php>). The [engineers’ account](https://www.mottmac.com/en/projects/harlech-castle-footbridge-uk/) describes the three spans.

[The plan](<https://www.worldhistory.org/image/11522/plan-of-harlech-castle/>) and [aerial view](<https://es.aerialviews.org/Castillo_de_Harlech.htm>) separate the four corner towers, the projecting gatehouse and the low outer wall. Look for [narrow openings against pale stone](<https://www.seeingthepast.com/blog/harlech-castle>) and [flags on the rear turrets](<https://www.overthehillandacrossthepond.com/blog/hwyl-fawr>). The [view inside](<https://www.worldhistory.org/image/11518/gatehouse-interior-harlech-castle/>) explains why those turrets rise behind the entrance.

## Recheck

Run the [course exporter](../../../../tools/blender/build_course.py) with `tools/blender/courses/penllech.json`. Check both Low and High through the bend as well as at each station. The rider should stay inside the clear road, the train should run along its rails and the bridge should meet the entrance. Exercise [motion and pause](../../../../frontend/e2e/race-world-penllech.spec.ts), [tyres and shadow](../../../../frontend/e2e/race-world-sun.spec.ts), [course selection and offline finish](../../../../frontend/e2e/race-world-previews.spec.ts).
