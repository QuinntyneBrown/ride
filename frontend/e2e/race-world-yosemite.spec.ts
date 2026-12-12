// Yosemite (#2252). Each moving landmark follows the ride clock while it is in view.
import { yosemiteValleyCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(yosemiteValleyCourseMap, [
    ['park shuttle', 140, 'shuttleTravel'],
    ['Bridalveil ribbon', 4820, 'veilBend'],
    ['Yosemite Falls', 9640, 'waterTravel'],
  ]),
);
