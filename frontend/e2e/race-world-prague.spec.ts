// L2-2191. Each moving landmark follows the ride clock while it is in view.
import { pragueCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pragueCourseMap, [
    ['Old Town Square bubbles', 3640, 'bubbleRise'],
    ['Vltava excursion boat', 10840, 'boatTravel'],
    ['Charles Bridge swans', 10840, 'swanGlide'],
  ]),
);
