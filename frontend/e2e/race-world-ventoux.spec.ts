// Mont Ventoux (#2244). Each moving landmark follows the ride clock while it is in view.
import { ventouxCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(ventouxCourseMap, [
    ['Ventoux climber', 140, 'pedalAngle'],
    ['mistral flag', 4940, 'flagTip'],
    ['Ventoux summit supporter', 8220, 'armAngle'],
  ]),
);
