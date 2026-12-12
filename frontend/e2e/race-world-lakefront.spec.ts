// L2-2153. Each moving landmark follows the ride clock while it is in view.
import { lakefrontCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lakefrontCourseMap, [
    ['Divvy rider on the Lakefront Trail', 7840, 'divvyStation'],
    ['Lake Michigan breaker', 5680, 'lakeBreakerHeight'],
    ['Chicago harbour sailboat', 1780, 'sailboatRoll'],
  ]),
);
