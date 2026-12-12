// L2-2179. Each moving landmark follows the ride clock while it is in view.
import { oktoberfestCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(oktoberfestCourseMap, [
    ['brass musician', 1860, 'brassBeat'],
    ['brewery dray', 3410, 'drayTravel'],
    ['Ferris wheel', 10190, 'wheelTurn'],
  ]),
);
