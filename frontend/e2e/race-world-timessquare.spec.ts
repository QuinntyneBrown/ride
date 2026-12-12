// Times Square (#2231). Each moving landmark follows the ride clock while it is in view.
import { timessquareCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(timessquareCourseMap, [
    ['Times Square countdown', 7220, 'countdownNumeral'],
    ['Broadway confetti', 8520, 'confettiHeight'],
    ['Duffy Square crowd breath', 5190, 'breathRadius'],
  ]),
);
