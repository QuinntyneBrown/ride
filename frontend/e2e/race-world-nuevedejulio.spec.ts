// L2-2177. Each moving landmark follows the ride clock while it is in view.
import { nueveDeJulioCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(nueveDeJulioCourseMap, [
    ['Buenos Aires taxi', 80, 'taxiTravel'],
    ['turning taxi wheels', 80, 'taxiRoll'],
    ['motorcycle courier', 80, 'motoTravel'],
    ['northbound 59', 3210, 'busTravel'],
    ['southbound 67', 3210, 'southboundTravel'],
    ['island pedestrian', 13620, 'crossingStride'],
    ['crossing countdown', 13620, 'crossingCountdown'],
  ]),
);
