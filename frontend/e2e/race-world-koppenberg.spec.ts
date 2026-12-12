// L2-2150. Each moving landmark follows the ride clock while it is in view.
import { koppenbergCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(koppenbergCourseMap, [
    ['Flanders lion flag', 3740, 'lionFold'],
    ['Koppenberg barrier spectator', 3740, 'spectatorLean'],
    ['Melden valley mist', 5320, 'valleyMistOffset'],
  ]),
);
