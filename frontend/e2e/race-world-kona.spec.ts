// L2-2149. Each moving landmark follows the ride clock while it is in view.
import { konaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(konaCourseMap, [
    ['Queen K time-trial rider', 3240, 'triathleteStation'],
    ['Mumuku fountain grass', 1530, 'grassLean'],
    ['Queen K heat shimmer', 4920, 'mirageOpacity'],
  ]),
);
