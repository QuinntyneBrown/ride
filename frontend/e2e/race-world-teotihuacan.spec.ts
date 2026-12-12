// Teotihuacán (#2230). Each moving landmark follows the ride clock while it is in view.
import { teotihuacanCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(teotihuacanCourseMap, [
    ['Teotihuacán balloon basket', 12780, 'basketHeight'],
    ['Teotihuacán stair visitor', 8480, 'stairStep'],
    ['Teotihuacán hat vendor', 17450, 'hatLift'],
  ]),
);
