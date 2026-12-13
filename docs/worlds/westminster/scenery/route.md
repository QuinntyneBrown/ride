# Westminster at blue hour

Keep the 6,450 m ride, collision-free traffic lanes, race clock and HUD unchanged.
Both detail levels should give a rider a sense of entering distinct parts of London
and coming back to the same river. The road bends and distances are theatrical.

## Frame plan

| Metres | Rider's left | Keep open in front | Rider's right |
| --- | --- | --- | --- |
| 140 | Green iron and the floodlit river front | Warm pools on dark tarmac and the bright clock | Black cabs and double-deckers with lit glazing |
| 315 | Buttresses and pointed pinnacles | The clock framed by a stepped roof | Bronze piers and tall vents |
| 1,220 | Court behind Canning Green | Treasury and garden terrace at the turn | Raised beds and statues under plane trees |
| 2,380 | Horse Guards forecourt and trees | Looking north to a column and gallery | Portland stone and corner cupolas |
| 4,340 | Stepped terraces leading to offices | A visible blue rim clear of the race bar | Jubilee Gardens and a low landing stage |
| 6,120 | Curved bank | River elevation with distinct roof heights | Approaching traffic, bridge and reflected light |

The bridge, park and quay use batched scenery. Keep trees out of the centre of
the Eye sightline. Model the warm windows, roof edges, road paint and light pools
at the scale seen from the bike. Use the existing rider camera and clock for all
moving parts. The historic and modern red buses share a footprint but have
different rear decks. The wheel carries 32 level capsules as its rim turns.

## Compare the ride

Each pair uses WebGL2 on High at 1600 × 900 with a 30-second ride clock,
30 km/h, crank angle 1.2 and no HUD. The earlier view comes from
[the first Westminster scenery pass](https://github.com/QuinntyneBrown/ride/commit/dee3052de82c2c6d638f6bf07e3bb5e36eeb4865).
For the catalogue use Low, a 768 × 576 frame and the orange jersey at
140 m for the thumbnail and 6,120 m for the setup photo.

| View | Before | After |
| --- | --- | --- |
| Westminster Bridge | ![Prior view at 140 m](before-140.jpg) | ![Updated view at 140 m](after-140.jpg) |
| Tower | ![Prior view at 315 m](before-315.jpg) | ![Updated view at 315 m](after-315.jpg) |
| Parliament Square | ![Prior view at 1220 m](before-1220.jpg) | ![Updated view at 1220 m](after-1220.jpg) |
| Whitehall | ![Prior view at 2380 m](before-2380.jpg) | ![Updated view at 2380 m](after-2380.jpg) |
| South Bank | ![Prior view at 4340 m](before-4340.jpg) | ![Updated view at 4340 m](after-4340.jpg) |
| Return | ![Prior view at 6120 m](before-6120.jpg) | ![Updated view at 6120 m](after-6120.jpg) |

Run the [Blender entry point](../../../../tools/blender/build_course.py) with
`tools/blender/courses/westminster.json` from the repository root. The physical
wheel supports are fixed in [the river model](../../../../tools/blender/westminster_river.py).
The moving hub at (−79, 67, 687) in Three.js coordinates, rim and pods belong
to [the traffic renderer](../../../../frontend/projects/world/src/westminster-traffic.ts).
Check the 4,340 m tablet view after changes to either.

## Photographic and architectural references

The new geometry and procedural lighting are original. These photographs, plans
and elevations guided the modelling alongside the existing local atlas.

- [Parliament's tower tour](https://virtualtours-assets.parliament.uk/elizabeth-tower/index.html), [the restored clock colours](https://www.parliament.uk/about/living-heritage/building/palace/big-ben/elizabeth-tower-and-big-ben-conservation-works-2017-/turning-big-bens-clock-dials-blue/) and the [east terrace](https://www.parliament.uk/visiting/venue-hire/commons/rooms/terrace/) inform dial trim, lantern scale and the river elevation. Compare [the bridge listing](https://historicengland.org.uk/listing/the-list/list-entry/1081058) with the [lantern close-ups](https://livinglondonhistory.com/seven-symbols-and-secrets-to-spot-on-westminster-bridge/) and [Portcullis House](https://www.hopkins.co.uk/projects/civic-and-culture/portcullis-house/) across the road.
- [The garden plan](https://www.london.gov.uk/media/109013/download#page=4), [the listed terraces](https://historicengland.org.uk/listing/the-list/list-entry/1001342), [the court facade](https://www.supremecourt.uk/about-the-building/architecture) and [Westminster Abbey dimensions](https://www.westminster-abbey.org/media/lnbl3alq/abbey-dimensions-for-web.pdf#page=1) establish which sides of the lawn have trees and where the tall rooflines belong.
- The street narrows between [the Treasury](https://historicengland.org.uk/listing/the-list/list-entry/1066103), [Horse Guards](https://historicengland.org.uk/listing/the-list/list-entry/1066100) and [the War Office](https://historicengland.org.uk/listing/the-list/list-entry/1224143). The [telephone kiosk listing](https://historicengland.org.uk/listing/the-list/list-entry/1393340) and [TfL shelter drawings](https://content.tfl.gov.uk/bus-stop-design-guidance.pdf#page=21) inform the smaller details.
- [Waterloo Bridge](https://historicengland.org.uk/listing/the-list/list-entry/1275000), [the National Theatre](https://historicengland.org.uk/listing/the-list/list-entry/1272324) and [the Jubilee bridges](https://lds-uk.com/projects/infrastructure/hungerford-bridge/) guide the second crossing. Compare [Jubilee Gardens](https://www.frostslandscapes.co.uk/case-studies/jubilee-gardens), [the Eye](https://www.londoneye.com/our-company/blog/how-the-london-eye-was-built/) and [County Hall](https://historicengland.org.uk/listing/the-list/list-entry/1358192) on the return.
