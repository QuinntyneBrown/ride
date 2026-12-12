// L2-2209. Each moving landmark follows the ride clock while it is in view.
import { shibuyaCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(shibuyaCourseMap, [
    ['scramble pedestrian', 720, 'pedestrianKnee'],
    ['QFRONT screen', 810, 'screenGlow'],
    ['JR train', 4790, 'trainPosition'],
  ]),
);
