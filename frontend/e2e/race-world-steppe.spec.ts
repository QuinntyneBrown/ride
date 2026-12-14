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

test(
  'wind carries smoke and scarf ends with the ride clock from the camp to sunset',
  movingLandmarks(steppeCourseMap, [
    ['Ger stovepipe smoke', 3160, 'smokeDrift'],
    ['Free end of the khadag', 9740, 'scarfLift'],
    ['Evening stovepipe smoke', 18740, 'smokeDrift'],
  ]),
);

test(
  'the leading forehoof and grazing heads move, pause and resume',
  movingLandmarks(steppeCourseMap, [
    ['Galloping horse forehoof', 6550, 'foreHoofLift'],
    ['Grazing yak', 13420, 'yakMuzzle'],
    ['Grazing horse', 18740, 'horseMuzzle'],
  ]),
);
