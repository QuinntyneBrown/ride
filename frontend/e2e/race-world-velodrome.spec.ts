// Lee Valley Velodrome (#2242). Each moving landmark follows the ride clock while it is in view.
import { leeValleyCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(leeValleyCourseMap, [
    ['pursuit rider', 1580, 'pedalAngle'],
    ['infield roller', 3140, 'rollerAngle'],
    ['lap bell', 8510, 'bellSwing'],
  ]),
);
