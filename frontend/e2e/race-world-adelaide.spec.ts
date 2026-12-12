// L2-064 AC6. Given a rider approaching each expo, the pennant follows the ride clock.
import { adelaideCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'Adelaide expo pennants flutter, hold on pause and move again on resume',
  movingLandmarks(adelaideCourseMap, [
    ['vineyard expo', 320, 'expoPennantAngle'],
    ['Willunga climb expo', 14115, 'expoPennantAngle'],
    ['finish expo', 16885, 'expoPennantAngle'],
  ]),
);
