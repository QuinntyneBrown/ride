// L2-2215. Each moving landmark follows the ride clock while it is in view.
import { stanleyparkCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stanleyparkCourseMap, [
    ['Brockton sailboat', 2040, 'boomAngle'],
    ['Inlet freighter', 3220, 'shipTravel'],
    ['Siwash tidal wash', 4480, 'washHeight'],
  ]),
);
