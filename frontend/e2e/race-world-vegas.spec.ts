// Vegas (#2240). Each moving landmark follows the ride clock while it is in view.
import { vegasCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(vegasCourseMap, [
    ['Bellagio fountain jet', 3840, 'jetHeight'],
    ['Strip limousine', 1860, 'limoTravel'],
    ['High Roller pod', 8810, 'podHeight'],
  ]),
);
