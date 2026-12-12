// L2-2210. Each moving landmark follows the ride clock while it is in view.
import { silverstoneCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(silverstoneCourseMap, [
    ['Stowe sports car', 4850, 'wheelRotation'],
    ['pit trolley', 1420, 'trolleyTravel'],
    ['Club marshal', 5480, 'flagAngle'],
  ]),
);
