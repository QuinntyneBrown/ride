// L2-2167. Each moving landmark follows the ride clock while it is in view.
import { montmartreCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(montmartreCourseMap, [
    ['Le Consulat terrace waiter', 80, 'waiterStep'],
    ['Place du Tertre painter', 4380, 'brushAngle'],
    ['Wallace fountain', 6020, 'waterPhase'],
  ]),
);
