// L2-2163. Each moving landmark follows the ride clock while it is in view.
import { merceCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(merceCourseMap, [
    ['gegant procession', 2240, 'giantTurn'],
    ['correfoc spark shower', 4580, 'sparkPhase'],
    ['Montjuïc fireworks', 12260, 'burstRadius'],
  ]),
);
