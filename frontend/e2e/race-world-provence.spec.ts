// L2-2194. Each moving landmark follows the ride clock while it is in view.
import { provenceCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(provenceCourseMap, [
    ['lavender spikes', 80, 'flowerLean'],
    ['hive bees', 6440, 'beeFlight'],
    ['harvest reel', 9630, 'reelAngle'],
  ]),
);
