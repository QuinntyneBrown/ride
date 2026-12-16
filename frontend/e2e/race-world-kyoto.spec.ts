// L2-2152. Each moving landmark follows the ride clock while it is in view.
import { kyotoCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kyotoCourseMap, [
    ['Kyoto falling blossom', 5420, 'blossomHeight'],
    ['Lake Biwa floating petal', 3280, 'canalPetalStation'],
    ['hanami visitor', 5420, 'hanamiStation'],
  ]),
);

test(
  'Approach moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kyotoCourseMap, [
    ['Sanmon visitor', 80, 'parasolTurn'],
    ['spot-billed ducks', 1540, 'duckStation'],
  ]),
);

test(
  'Crossing moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kyotoCourseMap, [
    ['calico cat', 3280, 'catTurn'],
    ['hanami photographer', 5420, 'cameraLift'],
  ]),
);

test(
  'Garden moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kyotoCourseMap, [
    ['indigo curtain', 7460, 'norenLift'],
    ['grey heron', 10040, 'heronTurn'],
  ]),
);
