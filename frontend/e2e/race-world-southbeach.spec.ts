// L2-2213. Each moving landmark follows the ride clock while it is in view.
import { southbeachCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(southbeachCourseMap, [
    ['Ocean Drive cleaner', 1340, 'broomAngle'],
    ['Breakwater neon', 2640, 'neonGlow'],
    ['Lummus Park skater', 4010, 'skaterKnee'],
  ]),
);
