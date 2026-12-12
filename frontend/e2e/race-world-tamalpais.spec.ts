// Mount Tamalpais (#2226). Each moving landmark follows the ride clock while it is in view.
import { tamalpaisCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tamalpaisCourseMap, [
    ['Marin club cyclist', 2310, 'clubCrank'],
    ['Marin inversion', 4770, 'fogDrift'],
    ['Stinson breaker', 9420, 'surfTravel'],
  ]),
);
