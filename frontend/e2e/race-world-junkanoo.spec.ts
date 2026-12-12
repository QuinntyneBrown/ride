// L2-2146. Each moving landmark follows the ride clock while it is in view.
import { junkanooCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(junkanooCourseMap, [
    ['Valley Boys lead costume', 2310, 'rushCrown'],
    ['Bay Street goatskin drummer', 4760, 'drumHand'],
    ['Roots cowbell player', 9480, 'cowbellHand'],
  ]),
);
