// L2-2166. Each moving landmark follows the ride clock while it is in view.
import { monacoCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(monacoCourseMap, [
    ['Port Hercule yacht', 80, 'yachtRoll'],
    ['Casino Square fountain', 3220, 'fountainPhase'],
    ['pit lane safety car', 6540, 'safetyStation'],
  ]),
);
