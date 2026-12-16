# Prospect Park in autumn

Both pictures at each station use a 1600 × 900 WebGL 2 canvas on High with no race controls, a 30 km/h rider, 30 seconds on the clock and crank phase 1.2. The first column of pictures shows [the previous revision](https://github.com/QuinntyneBrown/ride/commit/48eeb50b37856aa7384202aa007908b56586f35a). The second includes the changes to the camera. The mock links show the same views behind the HUD.

| Race mock | Original | Revised |
| --- | --- | --- |
| [drive, 80 m](../../../mocks/pages/race/prospect-drive.html) | [Before](before-80.jpg) | [After](after-80.jpg) |
| [meadow, 1,240 m](../../../mocks/pages/race/prospect-meadow.html) | [Before](before-1240.jpg) | [After](after-1240.jpg) |
| [plaza, 2,860 m](../../../mocks/pages/race/prospect-plaza.html) | [Before](before-2860.jpg) | [After](after-2860.jpg) |
| [market, 4,060 m](../../../mocks/pages/race/prospect-market.html) | [Before](before-4060.jpg) | [After](after-4060.jpg) |
| [lake, 5,130 m](../../../mocks/pages/race/prospect-lake.html) | [Before](before-5130.jpg) | [After](after-5130.jpg) |
| [boathouse, 11,920 m](../../../mocks/pages/race/prospect-boathouse.html) | [Before](before-11920.jpg) | [After](after-11920.jpg) |

## What to look for

The photographs informed original shapes and materials. The workout puts these places in reach of its existing 6.2 km lap, twice around the same park. The autumn morning brings together activity from several seasons and weekends.

### Park Drive

[NYC Tourism’s autumn ride](https://www.nyctourism.com/photo-galleries/fall-in-new-york-city/) shows green signal lenses inside yellow cases, white ladder paint and a mix of amber leaves and deep green crowns. The [Type B standards](https://forgotten-ny.com/2024/01/walking-in-the-park/) have [narrow neck rings, stepped feet and opaque lanterns](https://commons.wikimedia.org/wiki/File%3AUpright_companions_-_tree_and_lamp_post_in_Prospect_Park.jpg). [This grove](https://patch.com/new-york/parkslope/runners-fall-park-slope-5k-half-marathon-weekend) puts low slatted benches beside the walks.

The [2023 East Drive pilot drawing](https://www.bkmag.com/2023/03/07/prospect-park-loop-segment-to-be-repaved-and-redesigned-for-cyclists-pedestrians/) gives more space to walkers on the inside, a central cycling lane and a narrow outer path. The [city drawings](https://www.nyc.gov/html/dot/downloads/pdf/prospect-park-east-drive-mar2023.pdf) show a recurring set of cycle symbols. The [warm-up on a bend](https://streeteasy.com/blog/biking-in-new-york-the-citys-8-best-neighborhoods-for-cyclists/) shows a different hatched buffer. The game borrows from both layouts to fit its road.

### Long Meadow

[Early light on the knoll](https://commons.wikimedia.org/wiki/File%3AFall_Morning_Prospect_Park_Long_Meadow.jpg) picks out a single low golden crown against a darker tree line. [Park Slope apartment towers](https://commons.wikimedia.org/wiki/File%3ABrooklyn_View_from_Prospect_Park.JPG) step up above the canopy. The [disc photograph](https://www.bringfido.com/attraction/171) gives the dog's target its pale colour and low arc. [Long Meadow is among the morning off-leash areas](https://www.prospectpark.org/wp-content/uploads/filer_public/e5/5b/e55b20bb-4cf3-42ba-91ed-e51fc96b7378/dog_map_brochure_2021_for_website.pdf).

### Grand Army Plaza

The [landmark designation](https://s-media.nyc.gov/agencies/lpc/lp/0821.pdf) and [front view](https://www.americanlandmarks.org/post/soldiers-and-sailors-memorial-arch) show the proportions of the arch and the depth of the bronze groups. Give [Columbia and four horses](https://culturenow.org/site/quadriga-the-triumphal-progress-of-columbia) space against the sky. The [view from Park Slope](https://www.benjamestaylor.com/nycneighborhoods/park-slope-brooklyn) gives the plinths, dark eagles and surrounding apartments their scale.

### Weekend market

[GrowNYC](https://grownyc.org/locations/grand-army-plaza-greenmarket/) locates the Saturday greenmarket at the plaza. [Brooklyn Bicycle Co.](https://www.brooklynbicycleco.com/blogs/journal/this-is-the-place-i-was-telling-you-about-bike-tour) shows a crowded central aisle, green roofs and short valances over counters. The [winter market at Bartel-Pritchard](https://bklyner.com/bartel-pritchard-greenmarket-now-open-through-the-winter-southslope/) supplies details for the slatted apple crates. The hanging pan gives shoppers a working scale.

### Prospect Park Lake

Look for the [two levels of the painted bridge](https://www.nyctourism.com/places/prospect-park-lake/), the [rope collars on the restored rail](https://richmondiron.com/prospect-park-lake-brooklyn-cast-iron-railing-restoration/) and the [blue rental craft by the landing](https://commons.wikimedia.org/wiki/File:Great_Blue_Heron_and_human_fishing.jpg). The boat takes its shape and colour from that photograph of a past rental fleet. [Lakeside](https://lakeside.prospectpark.org/activity/book-your-boat/) has current rental information.

### The Lullwater

The [conservator’s photograph](https://www.bcausa.com/prospect-park-boathouse) shows nine arches, a narrow stripe above the upper gallery, capped vents on a red roof and cream globes on cast posts. [The close view](https://onthegrid.city/brooklyn/prospect-lefferts-gardens/boathouse-audubon-center) shows the fanlight spokes and projecting piers. The [Boathouse floor plan](https://www.prospectpark.org/wp-content/uploads/filer_public/fd/19/fd19d6e0-e1f6-4f97-ab16-15eab88fc135/prospect_park_boathouse_fp_1.pdf) gives the main room a width of about 30 metres. The doorways and lamp colours [repeat across the water](https://patch.com/new-york/windsorterrace/prospect-park-trying-find-new-caterer-boathouse-weddings-after-old-one). [The young swans](https://gothamist.com/arts-entertainment/baby-swans-are-the-new-stars-in-brooklyn-but-fame-comes-with-a-cost) trail the adults, low, grey and close together.

## Recheck after a bake

Build `tools/blender/courses/prospect.json` with [the exporter](../../../../tools/blender/build_course.py) and check each station on both laps. The rider should stay clear of other park users, road markings should follow the tarmac and the arch should have a clear opening. Use Low and High, then reduced motion. Check [movement, pause and lap alignment](../../../../frontend/e2e/race-world-prospect.spec.ts) and [the course previews and cached race](../../../../frontend/e2e/race-world-previews.spec.ts).
