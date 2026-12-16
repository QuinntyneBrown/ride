// L2-2194. Each moving landmark follows the ride clock while it is in view.
import { provenceCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(provenceCourseMap, [
    ['lavender spikes', 80, 'flowerLean'],
    ['quartering harrier', 80, 'harrierBank'],
    ['hive bees', 6440, 'beeFlight'],
    ['honey frame', 6440, 'frameHeight'],
    ['harvest reel', 9630, 'reelAngle'],
    ['cut edge of the lavender', 9630, 'cutEdge'],
    ['tractor wheel', 9630, 'tractorAngle'],
    ['Grande Fontaine droplets', 13720, 'waterHeight'],
    ['Puimoisson balloon', 17960, 'balloonHeight'],
  ]),
);
