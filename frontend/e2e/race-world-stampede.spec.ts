// L2-2214. Each moving landmark follows the ride clock while it is in view.
import { stampedeCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stampedeCourseMap, [
    ['Stampede brass and drums', 120, 'bassMallet'],
    ['White hat salute', 2230, 'hatTip'],
    ['Stampede parade float', 2230, 'floatAxle'],
    ['Stampede chuckwagon team', 4540, 'horseStride'],
    ['Chuckwagon wheel', 4540, 'wagonAxle'],
    ['Arena standard bearer', 6910, 'standardAngle'],
    ['Elbow River ripples', 9120, 'rippleTravel'],
    ['Midway chairs', 12650, 'chairTravel'],
    ['Stampede midway wheel', 12650, 'wheelAngle'],
  ]),
);
