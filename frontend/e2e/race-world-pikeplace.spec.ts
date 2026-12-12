// L2-2188. Each moving landmark follows the ride clock while it is in view.
import { pikeplaceCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pikeplaceCourseMap, [
    ['fish counter salmon', 1790, 'salmonFlight'],
    ['Post Alley coffee steam', 5220, 'steamRise'],
    ['Elliott Bay ferry', 7690, 'ferryTravel'],
  ]),
);
