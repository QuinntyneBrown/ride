// Winnats Pass (#2250). Each moving landmark follows the ride clock while it is in view.
import { winnatsPassCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(winnatsPassCourseMap, [
    ['gorge sheep', 6380, 'grazingAngle'],
    ['climbing cyclist', 7060, 'pedalAngle'],
    ['moorland walker', 9860, 'strideAngle'],
  ]),
);
