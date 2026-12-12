// Lake Tahoe (#2225). Each moving landmark follows the ride clock while it is in view.
import { tahoeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tahoeCourseMap, [
    ['Sand Harbor ripples', 3820, 'shoreRipple'],
    ['Zephyr Cove paddle', 7180, 'paddleAngle'],
    ['Tahoe City mooring', 15630, 'mooredHull'],
  ]),
);
