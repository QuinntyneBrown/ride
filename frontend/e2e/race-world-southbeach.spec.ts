// L2-2213. Each moving landmark follows the ride clock while it is in view.
import { southbeachCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(southbeachCourseMap, [
    ['Ocean Drive cleaner', 1340, 'broomAngle'],
    ['Breakwater neon', 2640, 'neonGlow'],
    ['Lummus Park skater', 4010, 'skaterKnee'],
  ]),
);

test(
  'dawn lights and the rescue pennant pause and resume with the rider',
  movingLandmarks(southbeachCourseMap, [
    ['Colony sign', 100, 'colonyLight'],
    ['Carlyle pier lights', 1340, 'carlyleLight'],
    ['lifeguard pennant', 5150, 'pennantTip'],
  ]),
);

test(
  'the beachwalk stride and trot pause and resume with the rider',
  movingLandmarks(southbeachCourseMap, [
    ['skater ankle', 4010, 'pushAnkle'],
    ['walker wrist', 4010, 'walkerWrist'],
    ['dog paw', 4010, 'dogPaw'],
  ]),
);
