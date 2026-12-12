// Veleta (#2241). Each moving landmark follows the ride clock while it is in view.
import { veletaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veletaCourseMap, [
    ['Pradollano lift cabin', 140, 'cabinHeight'],
    ['Veleta radio dish', 15260, 'dishAzimuth'],
    ['Veleta climbing cyclist', 24980, 'pedalAngle'],
  ]),
);
