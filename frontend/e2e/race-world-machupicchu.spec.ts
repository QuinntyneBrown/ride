// Issue #2158. Each moving landmark follows the ride clock while it is in view.
import { machupicchuCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(machupicchuCourseMap, [
    ['Consettur shuttle on the Hiram Bingham road', 3880, 'shuttleStation'],
    ['Urubamba current', 1740, 'riverPhase'],
    ['cloud on the ridge', 6220, 'cloudPosition'],
  ]),
);
