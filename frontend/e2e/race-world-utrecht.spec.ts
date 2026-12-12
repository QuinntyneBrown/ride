// Utrecht (#2237). Each moving landmark follows the ride clock while it is in view.
import { utrechtCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(utrechtCourseMap, [
    ['Utrecht cargo bicycle', 12320, 'cargoTravel'],
    ['Utrecht tour boat', 16780, 'boatTravel'],
    ['Nieuwegracht paddler', 16800, 'paddleAngle'],
  ]),
);
