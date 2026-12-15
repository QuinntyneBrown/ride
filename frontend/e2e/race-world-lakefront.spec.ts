// L2-2153. Each moving landmark follows the ride clock while it is in view.
import { lakefrontCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lakefrontCourseMap, [
    ['inline skating stride', 80, 'skatePush'],
    ['lakeside jogger', 80, 'runnerReach'],
    ['volleyball over the net', 3540, 'volleyballHeight'],
    ['Centennial Wheel', 9940, 'pierWheelTurn'],
    ['Divvy rider on the Lakefront Trail', 7840, 'divvyStation'],
    ['Lake Michigan breaker', 5680, 'lakeBreakerHeight'],
    ['boat crossing the harbour', 1780, 'sailingMetres'],
    ['Chicago harbour sailboat', 1780, 'sailboatRoll'],
  ]),
);
