// L2-2216. Each moving landmark follows the ride clock while it is in view.
import { stbernardCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stbernardCourseMap, [
    ['St Bernard summit lake', 12750, 'lakeRipple'],
    ['Hospice kennel dog', 15510, 'dogHead'],
    ['Swiss flag at the hospice footbridge', 15510, 'hospiceFlag'],
    ['Swiss border flag', 17090, 'flagFold'],
  ]),
);
