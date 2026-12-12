// L2-2219. Each moving landmark follows the ride clock while it is in view.
import { stpatricksCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stpatricksCourseMap, [
    ['Dublin pipe band', 6580, 'drumStroke'],
    ['Dublin parade puppet', 8710, 'puppetNod'],
    ['Dublin tricolour', 120, 'flagWave'],
  ]),
);
