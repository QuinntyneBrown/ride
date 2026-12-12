// L2-2222. Each moving landmark follows the ride clock while it is in view.
import { suburbiaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(suburbiaCourseMap, [
    ['Suburban lawn sprinkler', 2460, 'sprinklerAngle'],
    ['Suburban newspaper delivery', 3730, 'paperHeight'],
    ['Suburban porch neighbour', 4910, 'neighbourWave'],
  ]),
);
