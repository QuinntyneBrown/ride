// L2-2208. Each moving landmark follows the ride clock while it is in view.
import { sfhillsCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sfhillsCourseMap, [
    ['Powell cable car', 1380, 'cableCarWheel'],
    ['Telegraph Hill parakeets', 4220, 'wingLift'],
    ['Lombard car', 6720, 'steeringAngle'],
    ['bay ferry', 8360, 'ferryTravel'],
    ['bay fog bank', 8360, 'fogDrift'],
  ]),
);
