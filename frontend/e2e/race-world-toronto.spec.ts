// Toronto Waterfront Trail (#2232). Each moving landmark follows the ride clock while it is in view.
import { torontoCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(torontoCourseMap, [
    ['Queens Quay streetcar', 2630, 'streetcarPosition'],
    ['Toronto Island ferry', 9880, 'ferryCrossing'],
    ['Waterfront trail jogger', 140, 'runnerStride'],
  ]),
);
