// L2-2181. Each moving landmark follows the ride clock while it is in view.
import { oregonCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(oregonCourseMap, [
    ['wind-bent spruce', 80, 'spruceLean'],
    ['Heceta lantern', 14340, 'lanternSweep'],
    ['Boardman breaker', 18860, 'surfTravel'],
  ]),
);
