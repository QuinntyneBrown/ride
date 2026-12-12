// Zoncolan (#2253). Each moving landmark follows the ride clock while it is in view.
import { zoncolanOvaroCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(zoncolanOvaroCourseMap, [
    ['Zoncolan climber', 4910, 'pedalAngle'],
    ['pasture cow', 10910, 'grazingAngle'],
    ['summit tricolour', 12180, 'flagTip'],
  ]),
);
