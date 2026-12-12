// Trollstigen (#2235). Each moving landmark follows the ride clock while it is in view.
import { trollstigenCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(trollstigenCourseMap, [
    ['Trollstigen camper', 7280, 'camperTravel'],
    ['Stigfossen waterfall', 4980, 'waterPhase'],
    ['Trollstigen summit cloud', 9450, 'cloudTravel'],
  ]),
);
