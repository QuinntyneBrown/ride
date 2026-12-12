// L2-2221. Each moving landmark follows the ride clock while it is in view.
import { strasbourgCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(strasbourgCourseMap, [
    ['Strasbourg vin chaud steam', 3570, 'steamRise'],
    ['Strasbourg tree lights', 7210, 'treeGlow'],
    ['Strasbourg canal reflection', 9870, 'canalRipple'],
  ]),
);
