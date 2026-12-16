// L2-2200. Each moving landmark follows the ride clock while it is in view.
import { saguaroCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(saguaroCourseMap, [
    ['wash roadrunner', 2680, 'roadrunnerStride'],
    ['ramada quail', 7320, 'quailStep'],
    ['dawn hawk', 1210, 'hawkTurn'],
    ['dawn balloon', 1210, 'balloonHeight'],
    ['Gila woodpecker', 4810, 'woodpeckerPitch'],
  ]),
);
