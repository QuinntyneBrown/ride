// L2-2202. Each moving landmark follows the ride clock while it is in view.
import { santamonicaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(santamonicaCourseMap, [
    ['passenger under the canopy', 8490, 'passengerHeight'],
    ['banked West Coaster', 8490, 'coasterBank'],
    ['board paddle', 3210, 'paddleDepth'],
    ['trailing skate', 5060, 'heelHeight'],
    ['cruiser pedal stroke', 80, 'crankAngle'],
    ['tower pennant', 1860, 'flagTip'],
    ['Palisades skater', 5060, 'skaterStride'],
    ['Pacific Wheel gondola', 8490, 'gondolaRise'],
    ['West Coaster train', 8490, 'coasterTravel'],
  ]),
);
