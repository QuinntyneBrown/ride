// L2-2224. Each moving landmark follows the ride clock while it is in view.
import { sydneyHarbourCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sydneyHarbourCourseMap, [
    ['Sydney harbour ferry', 120, 'quayFerry'],
    ['Sydney midnight burst', 6770, 'burstRadius'],
    ['Sydney bridge cascade', 9230, 'cascadeFall'],
  ]),
);
