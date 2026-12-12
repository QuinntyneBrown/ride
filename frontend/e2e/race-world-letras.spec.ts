// L2-2155. Each moving landmark follows the ride clock while it is in view.
import { letrasCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(letrasCourseMap, [
    ['Fresno chiva', 3620, 'chivaStation'],
    ['Padua freight lorry', 11840, 'lorryStation'],
    ['Colombian road cyclist', 7680, 'localCyclist'],
    ['Ruta 50 cloud bank', 16920, 'cloudDrift'],
  ]),
);
