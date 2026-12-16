// L2-2211. Each moving landmark follows the ride clock while it is in view.
import { skyeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(skyeCourseMap, [
    ['Saltire at Carbost pier', 1780, 'pierFlag'],
    ['Highland cow', 3980, 'grazingAngle'],
    ['Fairy Pools waterfall', 6320, 'waterPhase'],
    ['Cuillin fog bank', 8840, 'fogPosition'],
  ]),
);
