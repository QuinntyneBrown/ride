// Issue #2159. Each moving landmark follows the ride clock while it is in view.
import { mardigrasCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(mardigrasCourseMap, [
    ['St. Charles streetcar', 80, 'streetcarStation'],
    ['brass band drum major', 3180, 'marchStride'],
    ['masked rider bead throw', 4740, 'beadHeight'],
  ]),
);
