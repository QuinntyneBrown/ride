// L2-2212. Each moving landmark follows the ride clock while it is in view.
import { songkranCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(songkranCourseMap, [
    ['Songkran bucket', 480, 'bucketTilt'],
    ['Khao San water jet', 480, 'jetReach'],
    ['Bangkok tuk-tuk', 1420, 'taxiWheel'],
  ]),
);
