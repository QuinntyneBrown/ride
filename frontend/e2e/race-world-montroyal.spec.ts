// L2-2169. Each moving landmark follows the ride clock while it is in view.
import { montroyalCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(montroyalCourseMap, [
    ['Camillien-Houde club cyclists', 80, 'clubStation'],
    ['Olmsted Road runner', 8190, 'runnerStride'],
    ['Beaver Lake water', 13030, 'lakePhase'],
  ]),
);
