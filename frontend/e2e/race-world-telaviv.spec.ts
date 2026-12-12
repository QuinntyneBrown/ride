// Tel Aviv Promenade (#2228). Each moving landmark follows the ride clock while it is in view.
import { telAvivCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(telAvivCourseMap, [
    ['Frishman volleyball', 4250, 'beachBall'],
    ['Gordon marina hull', 2080, 'gordonRoll'],
    ['Banana Beach wave', 8360, 'swashTravel'],
  ]),
);
