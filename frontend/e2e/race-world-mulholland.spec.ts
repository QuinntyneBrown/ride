// L2-2172. Each moving landmark follows the ride clock while it is in view.
import { mulhollandCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(mulhollandCourseMap, [
    ['plane above the Valley', 12060, 'planeBank'],
    ['viewing scope', 16420, 'scopePan'],
    ['palm fan', 5190, 'palmBend'],
    ['California quail', 8270, 'quailCall'],
    ['traffic below the turnout', 2630, 'freewayTravel'],
    ['convertible wheels', 80, 'wheelRoll'],
    ['coyote', 2630, 'coyoteLift'],
    ['ridge roadster', 80, 'carTravel'],
    ['canyon sage', 5190, 'sageSway'],
    ['overlook visitor', 16420, 'viewerTurn'],
  ]),
);
