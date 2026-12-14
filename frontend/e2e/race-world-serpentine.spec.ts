// L2-2206. Each moving landmark follows the ride clock while it is in view.
import { serpentineCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(serpentineCourseMap, [
    ['drying cormorant', 1290, 'wingSpread'],
    ['oar blade on recovery', 4510, 'featherAngle'],
    ['Lido swimmer', 2130, 'swimmerArm'],
    ['feeding swan', 3040, 'billHeight'],
    ['visitor pedalling', 80, 'pedalPhase'],
    ['visitor on lap two', 3398.75, 'pedalPhase'],
    ['runner recovering a foot', 620, 'heelLift'],
    ['Serpentine jogger', 620, 'joggerKnee'],
    ['Serpentine rowing boat', 4510, 'oarSweep'],
    ['Serpentine swan', 3040, 'swanHeading'],
  ]),
);
