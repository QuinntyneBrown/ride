// L2-2205. Each moving landmark follows the ride clock while it is in view.
import { sellaRondaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sellaRondaCourseMap, [
    ['Corvara cycling bunch', 200, 'bunchCrank'],
    ['Passo Sella motorbike', 7700, 'bankAngle'],
    ['Gardena refuge flag', 10100, 'flagTip'],
  ]),
);
