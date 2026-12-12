// L2-2223. Each moving landmark follows the ride clock while it is in view.
import { surfersCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(surfersCourseMap, [
    ['Gold Coast breaker', 4420, 'breakerTravel'],
    ['Gold Coast patrol flag', 9050, 'patrolFold'],
    ['Gold Coast tram', 12880, 'tramTravel'],
  ]),
);
