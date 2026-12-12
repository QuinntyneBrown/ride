// Valparaiso (#2239). Each moving landmark follows the ride clock while it is in view.
import { valparaisoCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(valparaisoCourseMap, [
    ['El Peral ascensor', 10350, 'ascensorClimb'],
    ['Valparaíso trolleybus', 20140, 'trolleyTravel'],
    ['Cerro Alegre dog', 14820, 'dogTravel'],
  ]),
);
