// Venice Beach (#2243). Each moving landmark follows the ride clock while it is in view.
import { veniceBeachCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veniceBeachCourseMap, [
    ['Venice bowl skater', 2640, 'skaterTravel'],
    ['boardwalk guitarist', 3810, 'strumAngle'],
    ['Pacific Park gondola', 6770, 'gondolaHeight'],
  ]),
);
