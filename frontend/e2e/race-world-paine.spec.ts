// L2-2184. Each moving landmark follows the ride clock while it is in view.
import { paineCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(paineCourseMap, [
    ['windblown coirón', 80, 'grassDrift'],
    ['grazing guanaco', 4570, 'guanacoHead'],
    ['Salto Grande spray', 7220, 'fallSpray'],
  ]),
);
