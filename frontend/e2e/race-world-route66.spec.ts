// L2-2199. Each moving landmark follows the ride clock while it is in view.
import { route66CourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(route66CourseMap, [
    ['highway tumbleweed', 80, 'weedRoll'],
    ['Holbrook freight locomotive', 1160, 'freightTravel'],
    ['Kingman classic car', 5130, 'chevyTravel'],
    ['Kingman whitewall', 5130, 'tyreAngle'],
    ['Oatman burro', 7260, 'burroStep'],
    ['Oatman foal', 7260, 'foalStep'],
  ]),
);
