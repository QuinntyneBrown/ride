// Tulips (#2236). Each moving landmark follows the ride clock while it is in view.
import { tulipsCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tulipsCourseMap, [
    ['Keukenhof sails', 4170, 'sailAngle'],
    ['Bollenstreek tulips', 5890, 'bloomSway'],
    ['Bollenstreek cyclist', 7640, 'cyclistTravel'],
  ]),
);
