// L2-2151. Each moving landmark follows the ride clock while it is in view.
import { kwaremontCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kwaremontCourseMap, [
    ['Kwaremont lion flag', 14650, 'kwaremontLion'],
    ['beer-tent spectator', 14120, 'marqueeFan'],
    ['village club banner', 13560, 'clubBanner'],
  ]),
);
