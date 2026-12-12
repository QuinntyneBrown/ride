// Tempelhof Field (#2229). Each moving landmark follows the ride clock while it is in view.
import { tempelhofCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tempelhofCourseMap, [
    ['Tempelhof kite canopy', 4910, 'kiteBank'],
    ['Allmende park runner', 7160, 'runnerStride'],
    ['Tempelhof windsock', 12640, 'windsockYaw'],
  ]),
);
