// L2-2195. Each moving landmark follows the ride clock while it is in view.
import { pueblosCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pueblosCourseMap, [
    ['El Tajo red-billed choughs', 15470, 'choughWing'],
    ['Olvera clapper', 20910, 'clapperAngle'],
    ['Tandem paddle', 6210, 'bladeLevel'],
    ['Merina sheep bell', 10660, 'bellSwing'],
    ['Olive grove drinking trough', 80, 'muzzleHeight'],
    ['Cloth overlooking Zahara', 3420, 'clothEdge'],
    ['Zahara reservoir boat', 6210, 'boatTravel'],
    ['El Tajo griffon', 15470, 'griffonFlight'],
    ['Olvera church bell', 20910, 'bellAngle'],
  ]),
);
