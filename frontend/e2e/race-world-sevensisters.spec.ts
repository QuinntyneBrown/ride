// L2-2207. Each moving landmark follows the ride clock while it is in view.
import { sevenSistersCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sevenSistersCourseMap, [
    ['Cuckmere kayak paddle', 930, 'paddleStroke'],
    ['Cuckmere sheep', 930, 'sheepNeck'],
    ['chalk brow gull', 2550, 'gullWing'],
    ['Birling Gap breaker', 5450, 'surfCrest'],
  ]),
);
