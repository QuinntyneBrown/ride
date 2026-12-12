// Tremola (#2234). Each moving landmark follows the ride clock while it is in view.
import { tremolaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tremolaCourseMap, [
    ['Tremola PostAuto', 8460, 'busTravel'],
    ['Tremola classic car', 8360, 'tourerTravel'],
    ['Gotthard climbing cyclist', 140, 'pedalAngle'],
  ]),
);
