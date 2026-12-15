// L2-2164. Each moving landmark follows the ride clock while it is in view.
import { miamiCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(miamiCourseMap, [
    ['Breakwater fan', 6040, 'fanTurn'],
    ['Bayside wheel', 8060, 'wheelAngle'],
    ['Cruiser whitewalls', 2880, 'wheelRoll'],
    ['Lifeguard tower pennant', 4360, 'flagTurn'],
    ['Colony lobby doors', 80, 'doorAngle'],
    ['Couple under an umbrella', 1440, 'stride'],
    ['Ocean Drive convertible', 2880, 'cruiserStation'],
    ['Lummus Park surf', 4360, 'surfPhase'],
    ['Breakwater kerb steam', 6040, 'steamRise'],
  ]),
);
