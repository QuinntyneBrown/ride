// Vienna (#2247). Each moving landmark follows the ride clock while it is in view.
import { viennaRingCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(viennaRingCourseMap, [
    ['Vienna Ring tram', 140, 'tramTravel'],
    ['Athena fountain', 2020, 'jetHeight'],
    ['Stadtpark cyclist', 4710, 'pedalAngle'],
  ]),
);
