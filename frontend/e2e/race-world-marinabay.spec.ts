// Issue #2160. Each moving landmark follows the ride clock while it is in view.
import { marinabayCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(marinabayCourseMap, [
    ['promenade jogger', 80, 'joggerStation'],
    ['Supertree crown lighting', 7580, 'groveHue'],
    ['Singapore Flyer capsule', 10120, 'capsuleHeight'],
  ]),
);
