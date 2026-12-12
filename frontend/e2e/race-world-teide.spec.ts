// Mount Teide (#2227). Each moving landmark follows the ride clock while it is in view.
import { teideCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(teideCourseMap, [
    ['Teide training cyclist', 5310, 'trainingCrank'],
    ['Teide cloud sea', 2780, 'tradeCloud'],
    ['Teide cable car', 10480, 'cabinTravel'],
  ]),
);
