// L2-2185. Each moving landmark follows the ride clock while it is in view.
import { palouseCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(palouseCourseMap, [
    ['glider below the summit', 12320, 'gliderBank'],
    ['hawk above the overlook', 17620, 'hawkBank'],
    ['harvest plume', 5480, 'dustRise'],
    ['Colfax locomotive', 8250, 'engineTravel'],
    ['meadowlark bill', 80, 'billLift'],
    ['wind pump wheel', 2760, 'pumpRotation'],
    ['wind pump rod', 2760, 'pumpStroke'],
    ['wheat heads', 80, 'grainSway'],
    ['combine reel', 5480, 'reelAngle'],
    ['Colfax grain hopper', 8250, 'hopperTravel'],
  ]),
);
