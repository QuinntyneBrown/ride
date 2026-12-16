// L2-2144. Each moving landmark follows the ride clock while it is in view.
import { joshuaTreeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(joshuaTreeCourseMap, [
    ['West entrance raven', 80, 'ravenHeading'],
    ['Hidden Valley climber', 4250, 'handHeight'],
    ['Jumbo Rocks belayer', 12370, 'belayHand'],
    ['Pinto Basin raven', 22310, 'ravenHeading'],
  ]),
);
