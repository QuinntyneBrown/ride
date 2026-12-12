// L2-2143. Each moving landmark follows the ride clock while it is in view.
import { jaipurCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jaipurCourseMap, [
    ['Holi dancer', 4580, 'throwHeight'],
    ['bazaar rickshaw', 6210, 'rickshawPosition'],
    ['gulal cloud', 4580, 'powderRise'],
  ]),
);
