// Winterlude (#2251). Each moving landmark follows the ride clock while it is in view.
import { winterludeOttawaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(winterludeOttawaCourseMap, [
    ['canal skater', 140, 'skateAngle'],
    ['festival pennant', 4120, 'flagTip'],
    ['ice gallery lights', 11340, 'lightLevel'],
  ]),
);
