// Wicklow (#2247). Each moving landmark follows the ride clock while it is in view.
import { wicklowGapCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(wicklowGapCourseMap, [
    ['blackface sheep', 6240, 'grazingAngle'],
    ['gap tricolour', 10150, 'flagTip'],
    ['low cloud', 8680, 'cloudTravel'],
  ]),
);
