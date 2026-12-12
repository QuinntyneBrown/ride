// L2-2204. Each moving landmark follows the ride clock while it is in view.
import { sellaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sellaCourseMap, [
    ['hairpin motorbike', 2460, 'motoLean'],
    ['meadow cow', 4920, 'grazingPitch'],
    ['Sassolungo cyclist', 7290, 'pelotonCrank'],
  ]),
);
