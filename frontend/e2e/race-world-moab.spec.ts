// L2-2165. Each moving landmark follows the ride clock while it is in view.
import { moabCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(moabCourseMap, [
    ['Colorado River current', 80, 'riverPhase'],
    ['slickrock mountain biker', 2180, 'trailStation'],
    ['trailhead dust', 2210, 'dustRise'],
  ]),
);
