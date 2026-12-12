// L2-2190. Each moving landmark follows the ride clock while it is in view.
import { poggioCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(poggioCourseMap, [
    ['Aurelia whitewash', 1840, 'surfRise'],
    ['summit tricolore', 7150, 'summitFold'],
    ['Via Roma pennant', 11410, 'finishFold'],
  ]),
);
