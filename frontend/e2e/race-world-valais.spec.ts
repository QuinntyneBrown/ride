// Valais (#2238). Each moving landmark follows the ride clock while it is in view.
import { valaisCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(valaisCourseMap, [
    ['Valais PostBus', 8920, 'busTravel'],
    ['Hérens grazing cow', 6730, 'grazingAngle'],
    ['Hérens cowbell', 6730, 'bellAngle'],
  ]),
);
