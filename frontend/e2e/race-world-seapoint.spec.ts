// L2-2203. Each moving landmark follows the ride clock while it is in view.
import { seaPointCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(seaPointCourseMap, [
    ['promenade runner', 80, 'runnerStride'],
    ['Saunders breaker', 690, 'breakerCrest'],
    ['Pavilion swimmer', 1130, 'swimmerStroke'],
    ['Winchester tandem wing', 1400, 'canopyBank'],
    ['Three Anchor Bay dolphin', 1558, 'dolphinHeight'],
    ['Blue Train driving wheel on lap two', 5975, 'wheelAngle'],
  ]),
);
