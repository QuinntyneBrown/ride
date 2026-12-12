// L2-2154. Each moving landmark follows the ride clock while it is in view.
import { lakeLouiseCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lakeLouiseCourseMap, [
    ['Lake Louise canoe paddle', 1220, 'canoeStroke'],
    ['lakeshore hiker with poles', 2680, 'hikerStride'],
    ['Bow Valley road cyclist', 4140, 'valleyCyclist'],
  ]),
);
