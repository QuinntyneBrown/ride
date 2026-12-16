// L2-2220. Each moving landmark follows the ride clock while it is in view.
import { stradeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stradeCourseMap, [
    ['Strade gravel bunch', 4590, 'gravelCrank'],
    ['Strade tyre dust', 4590, 'dustTravel'],
    ['Strade tifosi', 6370, 'tifosoFlag'],
    ['Siena finishing straight', 8200, 'campoFlag'],
  ]),
);
