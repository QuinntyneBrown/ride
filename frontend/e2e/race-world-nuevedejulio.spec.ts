// L2-2177. Each moving landmark follows the ride clock while it is in view.
import { nueveDeJulioCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(nueveDeJulioCourseMap, [
    ['Buenos Aires taxi', 80, 'taxiTravel'],
    ['Metrobus colectivo', 3210, 'busTravel'],
    ['island pedestrian', 13620, 'crossingStride'],
  ]),
);
