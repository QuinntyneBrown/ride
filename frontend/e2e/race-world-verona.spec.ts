// Verona (#2245). Each moving landmark follows the ride clock while it is in view.
import { veronaArenaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veronaArenaCourseMap, [
    ['Torricelle lead rider', 140, 'pedalAngle'],
    ['Adige current', 11430, 'waterPhase'],
    ['arena finish scarf', 23970, 'scarfTip'],
  ]),
);
