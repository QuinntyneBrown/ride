// L2-2168. Each moving landmark follows the ride clock while it is in view.
import { montrealCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(montrealCourseMap, [
    ['food counter steam', 6770, 'steamRise'],
    ['Roddick clock hand', 9120, 'clockAngle'],
    ['fountain centre jet', 3310, 'blastHeight'],
    ['Village pendant strand', 4890, 'strandAngle'],
    ['street trombone slide', 80, 'slideStroke'],
    ['drummer’s stick', 1760, 'stickLift'],
    ['Place des Festivals band', 1760, 'bandBeat'],
    ['festival crowd', 1760, 'crowdBeat'],
    ['Place des Arts jets', 3310, 'jetHeight'],
  ]),
);
