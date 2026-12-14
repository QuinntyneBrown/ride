// L2-2191. Each moving landmark follows the ride clock while it is in view.
import { pragueCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pragueCourseMap, [
    ['Old Town Square bubbles', 3640, 'bubbleRise'],
    ['Orloj procession', 6120, 'apostleTurn'],
    ['Vltava excursion boat', 10840, 'boatTravel'],
    ['Charles Bridge swans', 10840, 'swanGlide'],
    ['gull over the Vltava', 10840, 'gullBank'],
    ['Kampa mill wheel', 11075, 'millAngle'],
    ['Lesser Town tram', 14290, 'tramTravel'],
  ]),
);
