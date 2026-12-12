// L2-2147. Each moving landmark follows the ride clock while it is in view.
import { kilaueaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kilaueaCourseMap, [
    ['Wahinekapu vent', 1540, 'ventRise'],
    ['Sulphur Banks fumarole', 2620, 'sulphurDrift'],
    ['Halemaʻumaʻu lava lake', 5680, 'lakeGlow'],
  ]),
);
