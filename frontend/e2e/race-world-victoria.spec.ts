// Victoria Harbour (#2246). Each moving landmark follows the ride clock while it is in view.
import { victoriaHarbourCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(victoriaHarbourCourseMap, [
    ['Star Ferry', 1720, 'ferryTravel'],
    ['red-sailed junk', 5160, 'junkTravel'],
    ['Symphony beam', 9180, 'beamAngle'],
  ]),
);
