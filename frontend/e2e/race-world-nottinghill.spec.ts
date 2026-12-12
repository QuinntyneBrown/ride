// L2-2176. Each moving landmark follows the ride clock while it is in view.
import { nottingHillCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(nottingHillCourseMap, [
    ['feathered masquerader', 1040, 'masStep'],
    ['steel pan float', 3090, 'panTravel'],
    ['jerk grill smoke', 5610, 'smokeRise'],
  ]),
);
