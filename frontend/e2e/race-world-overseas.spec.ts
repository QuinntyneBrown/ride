// L2-2183. Each moving landmark follows the ride clock while it is in view.
import { overseasCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(overseasCourseMap, [
    ['Marathon coconut palm', 80, 'palmSway'],
    ['Moser Channel fishing boat', 4420, 'boatTravel'],
    ['historic-span pelican', 6310, 'pelicanWing'],
  ]),
);
