// L2-2157. Each moving landmark follows the ride clock while it is in view.
import { loireCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(loireCourseMap, [
    ['Loire à Vélo touring cyclist', 80, 'touringStation'],
    ['Chenonceau arch reflection', 6580, 'archRipple'],
    ['Amboise riverboat', 8920, 'toueStation'],
  ]),
);
