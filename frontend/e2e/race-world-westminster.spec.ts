// Westminster (#2247). Each moving landmark follows the ride clock while it is in view.
import { westminsterRushCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(westminsterRushCourseMap, [
    ['red double-decker', 140, 'busTravel'],
    ['black London cab', 2380, 'cabTravel'],
    ['London Eye', 4620, 'wheelAngle'],
  ]),
);
