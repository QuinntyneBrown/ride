// L2-2178. Each moving landmark follows the ride clock while it is in view.
import { okinawaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(okinawaCourseMap, [
    ['village cycad', 2760, 'cycadSway'],
    ['coral beach swimmer', 11830, 'swimmerStroke'],
    ['Manzamo surf', 16190, 'foamTravel'],
  ]),
);
