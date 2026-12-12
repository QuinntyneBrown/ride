// L2-2174. Each moving landmark follows the ride clock while it is in view.
import { napaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(napaCourseMap, [
    ['wine country convertible', 6180, 'carTravel'],
    ['roadside mustard', 1460, 'flowerSway'],
    ['shoulder cyclist', 7840, 'cyclistPedal'],
  ]),
);
