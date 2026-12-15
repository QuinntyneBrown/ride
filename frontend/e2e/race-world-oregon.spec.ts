// L2-2181. Each moving landmark follows the ride clock while it is in view.
import { oregonCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(oregonCourseMap, [
    ['surfacing grey whale', 14340, 'whalePitch'],
    ['Boardman spray', 18860, 'sprayRise'],
    ['harbour seal', 6830, 'sealLook'],
    ['Yaquina lantern', 6830, 'yaquinaLens'],
    ['Newport crab boat', 9960, 'boatHeave'],
    ['fish windsock', 80, 'sockBend'],
    ['returning tufted puffin', 3180, 'puffinStroke'],
    ['wind-bent spruce', 80, 'spruceLean'],
    ['Heceta lantern', 14340, 'lanternSweep'],
    ['Boardman breaker', 18860, 'surfTravel'],
  ]),
);
