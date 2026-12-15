// L2-2156. Each moving landmark follows the ride clock while it is in view.
import { lisbonCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lisbonCourseMap, [
    ['Alfama Remodelado tram', 80, 'tramStation'],
    ['Alfama laundry line', 2180, 'laundryLift'],
    ['Santa Luzia pedestrian', 3360, 'residentStride'],
  ]),
);

test(
  'Approach moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lisbonCourseMap, [
    ['Remodelado wheel', 80, 'tramWheel'],
    ['Sé bell', 1040, 'bellSwing'],
    ['Sé clapper', 1040, 'clapperSwing'],
  ]),
);

test(
  'Alfama moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lisbonCourseMap, [
    ['Beco guitarist', 2180, 'guitarPick'],
    ['Santa Luzia bougainvillea', 3360, 'flowerSway'],
  ]),
);

test(
  'River and castle moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lisbonCourseMap, [
    ['Portas do Sol varino', 4700, 'varinoCrossing'],
    ['Castelo peacock display', 6020, 'fanSpread'],
    ['Castelo peacock head', 6020, 'crestLift'],
  ]),
);
