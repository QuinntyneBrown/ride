// L2-2175. Each moving landmark follows the ride clock while it is in view.
import { northShoreCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(northShoreCourseMap, [
    ['Waimea breaker', 2860, 'waveCrest'],
    ['Pipeline surfer', 4490, 'surferStride'],
    ['shrimp truck customer', 8490, 'queueTurn'],
  ]),
);
