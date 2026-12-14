# Riding the Calzada de los Muertos

The 22.275 km Threshold Pyramid route keeps the existing race line and six rider views. The landscape interprets today's archaeological site, with exaggerated spacing, a festival market and a morning flight.

## 1. The ceremonial axis

Given the rider reaches the Citadel, the Avenue, the Sun plaza or the last approach to the Moon, when looking ahead, they see depth in the stepped walls, vegetation between the ruins and the track, and a continuous sky. The Sun stands on the right. The Moon closes the northern view. The way to the line remains clear.

## 2. Life in the valley

Given the rider is approaching 12.78 km or 17.45 km, when looking up toward the hills or across to the shaded stalls, they see different brightly coloured balloons or patterned textiles. Pausing stops the flight, the stair visitor and the hat seller. Both quality settings retain the focal details.

## Reference study

Camera distances are in race metres. The sources guide the geometry, materials and colours. No photographs from the web are bundled with these changes.

| View | Visual references | Interpretation |
| --- | --- | --- |
| 140 | [INAH on La Ciudadela](https://lugares.inah.gob.mx/es/pagina-de-elemento/2736), [The Met's stone head](https://www.metmuseum.org/art/collection/search/320347) | A focus on the surviving, exposed part of the stepped facade. Repeating collars, square jaws and paired alternating heads project over the sloping base. |
| 4,200 | [Masonry layers](https://www.scottnovis.com/teotihuacan-day/), [Brandt Maxwell's field photographs](https://www.geographylists.com/teotihuacan.html), [INAH vegetation survey](https://revistas.inah.gob.mx/index.php/elcorreodelrestaurador/article/download/21301/22698/44499#page=2) | Dark volcanic rock with pale chinking, grass verges, maguey, nopal, and occasional pepper trees. |
| 8,480 | [Arqueología Mexicana](https://arqueologiamexicana.mx/mexico-antiguo/la-piramide-del-sol), [frontal photograph by Malkowo](https://commons.wikimedia.org/wiki/File:Teotihuacan_Sun_Front.jpg) | The restored outline, its inset upper step and changes of width along the west stair. |
| 12,780 | [Dawn photographs](https://www.drewarmstrong.com/mexico-city), [Teotihuacán balloon gallery](https://hotairballoonteotihuacan.com/gallery/), [BB70Z profile](https://kubicekballoons.com/en/passenger-balloon-envelope-bb70z/) | Early light, a spread of flight heights and a nearly circular envelope above a narrow skirt. |
| 17,450 | [Artisans at the pyramids](https://spanish.xinhuanet.com/americadelnorte/2021-03/01/c_139774546.htm), [serape](https://www.metmuseum.org/art/collection/search/318970), [obsidian crafts](https://www.amigosmap.org.mx/conoce-a-agapito-hernandez/) | A festive interpretation of blanket displays, straw hats and stone souvenirs. |
| 22,050 | [INAH plaza description](https://lugares.inah.gob.mx/es/pagina-de-elemento/2745), [Yifan Zou's sightline photo](https://www.academia.edu/figures/9937511/figure-8-view-from-position-at-the-southern-entrance-of-the), [Palace of Quetzalpapálotl](https://www.aragon.unam.mx/teotihuacan/content/edificios_generales/palquet.php) | Nested platforms frame the approach in front of the northern ridge. |

The [site's colour-coded areas](https://www.contrareplica.mx/nota-Renovaran-identidad-grafica-en-la-zona-arqueologica-de-Teotihuacan-2023291110) inspired four original markers. The [surviving puma](https://lugares.inah.gob.mx/es/pagina-de-elemento/2742) guided the plaster colours and banding at 19.24 km.

## Rebuild and compare

Run `blender --background --factory-startup --python-exit-code 1 --python tools/blender/build_course.py -- tools/blender/courses/teotihuacan.json` from the repository root. This regenerates the editable scene, GLB and landscape placements. The existing seven course textures stay local. The course module builds one small set of flight meshes and a shared atlas from its own drawings and the course's existing stone carving texture.

Use the positions above at 30 km/h and 30 seconds of ride time, with crank angle 1.2, motion enabled and an empty field. The paired views use WebGL2, High, 1600 × 900. The left images in the PR are from f2d0b19, the previous branch tip. Catalogue views use the Moon approach and Sun stairs with the orange jersey on Low at 768 × 576.

The finish sits in front of the steps. Deliberately compressed sightlines and enlarged details make distant architecture visible at chase resolution. The market and balloons interpret the surrounding valley. This is a game route through the complex, with uninterrupted clearance through the courts and the class's original grades.
