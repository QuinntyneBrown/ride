# Southbound on the Seven Mile Bridge

The Gulf is on the rider’s right. From Marathon, follow the blue and yellow tram as far as Pigeon Key. Beyond the island the gaps in the old railway let you pick out the channel and, much later, the end of the public fishing pier. The ride compresses the crossing to fit the 8.305 km workout. The camera, scale and landmark spacing serve the views from the bicycle.

## Six views

These are matching High WebGL 2 captures at 1600 × 900 without the HUD. Both passes use the same rider, 30 km/h, 30 seconds elapsed and crank phase 1.2. Compare [the original branch](https://github.com/QuinntyneBrown/ride/commit/ce33feb788856da1f8b2cbc85637025c4a4fd983) with the new scenery and camera. Open the mock to review panel clearance.

| Race mock | Original | Revised |
| --- | --- | --- |
| [Marathon, 80 m](../../../mocks/pages/race/overseas-marathon.html) | [Before](before-80.jpg) | [After](after-80.jpg) |
| [Old Seven Mile Bridge, 1,510 m](../../../mocks/pages/race/overseas-viaduct.html) | [Before](before-1510.jpg) | [After](after-1510.jpg) |
| [Pigeon Key, 2,870 m](../../../mocks/pages/race/overseas-pigeon.html) | [Before](before-2870.jpg) | [After](after-2870.jpg) |
| [Moser Channel, 4,420 m](../../../mocks/pages/race/overseas-channel.html) | [Before](before-4420.jpg) | [After](after-4420.jpg) |
| [Fred the Tree, 6,310 m](../../../mocks/pages/race/overseas-gap.html) | [Before](before-6310.jpg) | [After](after-6310.jpg) |
| [Little Duck Key, 8,020 m](../../../mocks/pages/race/overseas-bahia.html) | [Before](before-8020.jpg) | [After](after-8020.jpg) |

## Photographic references

The geometry, materials and animation are original. These photographs and drawings guided the work.

### The two bridges

[The Marathon approach](https://www.aaroads.com/guides/us-001-south-marathon-fl) shows the black rectangles under the white arrows, inset reflectors, changes in the passing lines and power lines crossing the road. [At the trail entrance](https://trailcooking.com/2024/01/05/florida-keys-old-7-mile-bridge-trail-%F0%9F%91%A3/) a green sign stands against the leaning coconuts.

The [trail plan, page 104](https://floridadep.gov/sites/default/files/FloridaKeysOverseasHeritageTrail.pdf#page=104) distinguishes the missing steel span beyond the island, the former swing bridge over Moser Channel and a missing arch near the fishing pier. Follow the existing structures in the drawing. The [Historic American Engineering Record](https://tile.loc.gov/storage-services/master/pnp/habshaer/fl/fl0200/fl0293/data/fl0293data.pdf#page=22) puts the plate girders before the concrete arches on this heading. Use roughly 24 m girder spans and 13 m arch centres, with the flared deck above the narrower piers.

### The tram and the island

[The locomotive](https://www.yahoo.com/lifestyle/pigeon-key-express-finally-165446340.html) has a yellow grille, a blue boiler and a dark cab window. In [the side view](https://visitfloridakeys.com/plan-your-trip/plan-book/itineraries/great-walks/seven-mile-bridge), the yellow gates repeat under a blue canopy. The [Keys tourism office](https://media.visitfloridakeys.com/whats-new-in-the-florida-keys--key-west-for-fall-2022/) describes the two passenger cars.

[An aerial view](https://snorkelandhike.com/things-to-do-in-marathon-fl/) places the sea pool between the modern highway and the old deck. Look for one clipped corner, the dark bank of [solar panels](https://pigeonkey.net/education-with-the-saltwater-pool/) and the curve at the foot of the [timber ramp](https://www.alhi.com/blog/post/destination-duck-key/). The [yellow cottage](https://matadornetwork.com/read/pigeon-key-florida/) has white porch rails, shaded windows and steps above the sand. The [dock](https://www.travelingwithaga.com/things-to-do-in-marathon/) has paired pilings and a little thatched roof.

### The channel and the arches

[From a yacht](https://forums.sailboatowners.com/threads/seven-mile-bridge-marathon.1249933843/) the old deck sits low beside the navigation hump. A pale wake narrows toward the stern of the [centre-console launch](https://www.hennessysportfishing.com/meet-the-captains). Look for the long bill, folded neck and spread wingtips in [Carol Ellis’s pelican photographs](https://www.carolellis.com/journal/category/pelican).

[The engineers’ view](https://www.asce.org/publications-and-news/civil-engineering-source/article/2026/04/29/fred-the-tree) and [WLRN’s winter photograph](https://www.wlrn.org/news/2020-12-10/a-keys-holiday-mystery-the-annual-decoration-of-fred-the-tree) show Fred and a smaller tree one arch apart. Each grows from the old deck above a pier. The [fishing carts and buckets](https://cudamanadventures.com/fishing-the-florida-key-bridges/bridge-fishing-in-the-florida-keys/) belong on the narrow, pale-railed [western pier](https://gis.myfwc.com/boating_guides/FLORIDA_KEYS/pages/fishing_piers/Seven_Mile_Bridge_West/index.html) beyond the last break.

### Landfall

[The road south](https://www.aaroads.com/guides/us-001-south-lower-keys-fl) reaches Little Duck Key first. The historic Bahia Honda truss is farther down US 1. [Monroe County](https://monroecounty-fl.gov/1344/Little-Duck-Key-Veterans-Memorial-Beach) puts the park on the Atlantic side. [The beach from above](https://unsplash.com/photos/an-aerial-view-of-a-beach-with-umbrellas-and-chairs-NGw5-8IQvzo) shows thatched shelters along pale sand interrupted by palms and streaks of vegetation.

## Checks

Rebuild with [the Blender exporter](../../../../tools/blender/build_course.py) and `tools/blender/courses/overseas.json`. Ride through all six stations plus the western pier at 7,156 m in High and Low. Check the alignment of the tram wheels with the old deck, look for water through each gap and watch the rider between the HUD panels. Exercise [motion and pause](../../../../frontend/e2e/race-world-overseas.spec.ts) and [previews and offline completion](../../../../frontend/e2e/race-world-previews.spec.ts).
