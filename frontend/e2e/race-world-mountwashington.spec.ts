// L2-2170. Each moving landmark follows the ride clock while it is in view.
import { mountWashingtonCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(mountWashingtonCourseMap, [
    ['Cog Railway locomotive', 8490, 'trainTravel'],
    ['summit cloud bank', 10320, 'cloudTravel'],
    ['summit spectator cowbell', 12310, 'bellSwing'],
  ]),
);
