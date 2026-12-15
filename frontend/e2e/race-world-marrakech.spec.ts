// Issue #2161. Each moving landmark follows the ride clock while it is in view.
import { marrakechCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'Souk moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(marrakechCourseMap, [
    ['market donkey', 4320, 'donkeyStride'],
    ['market cart', 4320, 'cartWheel'],
    ['suspended brass lantern', 6680, 'lampSwing'],
    ['Semmarine scooter', 6680, 'scooterStation'],
  ]),
);

test(
  'Square moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(marrakechCourseMap, [
    ['tea service', 80, 'teaLift'],
    ['charcoal fan', 2160, 'fanSweep'],
    ['grill smoke', 2160, 'smokeHeight'],
  ]),
);

test(
  'Ramparts and performers moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(marrakechCourseMap, [
    ['frame drum', 9240, 'drumBeat'],
    ['nesting stork', 12240, 'storkWing'],
    ['square musician', 9240, 'musicianTilt'],
  ]),
);
