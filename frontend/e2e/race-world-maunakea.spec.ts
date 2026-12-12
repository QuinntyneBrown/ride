// L2-2162. Each moving landmark follows the ride clock while it is in view.
import { maunakeaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(maunakeaCourseMap, [
    ['māmane cloud bank', 4420, 'cloudDrift'],
    ['summit road service vehicle', 14740, 'serviceStation'],
    ['Gemini enclosure', 25240, 'enclosureAngle'],
  ]),
);
