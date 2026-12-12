// L2-2218. Each moving landmark follows the ride clock while it is in view.
import { steppeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(steppeCourseMap, [
    ['Steppe horse herd', 6550, 'horseStride'],
    ['Ovoo khadag', 9740, 'scarfFold'],
    ['Mounted steppe herder', 13420, 'herderTravel'],
  ]),
);
