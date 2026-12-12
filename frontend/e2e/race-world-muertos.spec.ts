// L2-2171. Each moving landmark follows the ride clock while it is in view.
import { muertosCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(muertosCourseMap, [
    ['giant catrina puppet', 1440, 'catrinaSway'],
    ['monarch dancer', 2680, 'wingTurn'],
    ['alebrije parade float', 5520, 'floatTravel'],
  ]),
);
