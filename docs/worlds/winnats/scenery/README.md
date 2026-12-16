# Reading the Winnats landscape

The landmarks follow the ride’s interval plan. Distances refer to positions in the game. The scenery uses original Blender geometry and the course’s existing textures. The linked photographs informed the modelling and are not packaged with the course.

| Station | What to look for | Image references |
| --- | --- | --- |
| Castleton · [140 m](after-140.jpg) | Cottages sit behind a low wall. The small square keep of Peveril Castle and the broken outer wall rise above the village. | [Peter Barr, Pindale Road](https://www.geograph.org.uk/photo/3713473) and [JThomas, Peveril Castle](https://www.geograph.org.uk/photo/8139246) |
| Lower grid · [4,820 m](after-4820.jpg) | Speedwell’s pale gable and the timber place board frame the approach to the grid. The white field gates sit beyond the rails. | [Michael Ely, Speedwell Cavern](https://www.geograph.org.uk/photo/1193896) and [David Dixon, cattle grid](https://www.geograph.org.uk/photo/3989723) |
| Limestone · [6,380 m](after-6380.jpg) | Crags descend as linked ribs, with scree thinning out towards the sheep. | [Andrew Hill, Winnats Pass](https://www.geograph.org.uk/photo/3157419) and [Derek Harper, grazing land](https://www.geograph.org.uk/photo/4065617) |
| Ramp · [7,060 m](after-7060.jpg) | The uphill bend cuts into the turf. Notice the small roadside grit boxes that riders use to break up the climb. | [Digital Cyclist, the climb](https://digitalcyclist.co.uk/cycling/top-hills/winatts-pass-peak-district-uk/) and [PJAMM Cycling, the gorge](https://pjammcycling.com/climb/905.Winnats%20Pass) |
| Mam Tor · [9,860 m](after-9860.jpg) | Gullies cut through the dark mudstone and projecting sandstone ledges under the grassy crest. | [British Geological Survey, landslide photographs](https://www.bgs.ac.uk/case-studies/mam-tor-derbyshire-landslide-case-study/) and [Anne Burgess, east face](https://www.geograph.org.uk/photo/4066609) |
| Hope · [12,980 m](after-12980.jpg) | The field boundaries run away from the road, picking up the narrower strips near the valley floor. | [Chris Wimbush, Pindale Farm](https://www.geograph.org.uk/photo/1507814) and [Castleton and Hope Historical Societies, field photographs](https://castletonhistorical.co.uk/wp-content/uploads/2016/10/castleton-hope-medieval-self-guided-trail2.pdf) |

## Modelling notes

The [Castleton Conservation Area Appraisal](https://www.peakdistrict.gov.uk/__data/assets/pdf_file/0028/68248/CASTLETON-ADOPTED-APPRAISAL.pdf) shows the village rooflines, chimney pots and surviving strip fields. The walls step over the folds of the land with a battered cross-section and separate coping stones. A raised terrace supports the cottages and closes the gap to the valley on the right.

The [Geological Conservation Review](https://geoguide.scottishgeologytrust.org/p/gcr12/gcr12_winnatspass) describes steep dry slopes in Winnats Pass. Broken limestone ribs, loose scree and small patches of [Jacob’s ladder](https://www.ukwildflowers.com/Web_pages/polemonium_caeruleum_jacobs_ladder.htm) leave open areas of turf around grazing sheep. Beyond the grid the warm, stepped face of [Mam Tor](https://www.bgs.ac.uk/discovering-geology/maps-and-resources/office-geology/mam-tor-derbyshire/) marks a change in geology.

The [terrain generator](../../../../tools/blender/winnats.py) supplies ground heights to the [landmark builder](../../../../tools/blender/winnats_landmarks.py). The [placement profile](../../../../tools/blender/landscapes/winnats.json) keeps the shared meadow plants away from entrances and animated groups.
