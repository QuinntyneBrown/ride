// L2-2195. Each moving landmark follows the ride clock while it is in view.
import { pueblosCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pueblosCourseMap, [
    ['Zahara reservoir boat', 6210, 'boatTravel'],
    ['El Tajo griffon', 15470, 'griffonFlight'],
    ['Olvera church bell', 20910, 'bellAngle'],
  ]),
);
