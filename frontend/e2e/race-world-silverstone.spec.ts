// L2-2210. Each moving landmark follows the ride clock while it is in view.
import { silverstoneCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(silverstoneCourseMap, [
    ['Stowe steering', 4850, 'steeringAngle'],
    ['clubhouse flag', 1420, 'clubFlag'],
    ['tyre trolley wheel', 1420, 'rollerAngle'],
    ['Becketts flags', 3180, 'standFlag'],
    ['Hangar flags', 4150, 'bridgeFlag'],
    ['pit cyclist', 100, 'trainerLean'],
    ['pit cyclist on the second lap', 5643.75, 'trainerLean'],
    ['Stowe sports car', 4850, 'wheelRotation'],
    ['pit trolley', 1420, 'trolleyTravel'],
    ['Club marshal', 5480, 'flagAngle'],
  ]),
);
