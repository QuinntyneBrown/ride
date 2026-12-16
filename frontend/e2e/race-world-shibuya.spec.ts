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

test(
  'umbrella and reflected display freeze with the scramble',
  movingLandmarks(shibuyaCourseMap, [
    ['umbrella canopy', 720, 'canopyHeight'],
    ['screen reflection', 810, 'pavementGlow'],
  ]),
);

test(
  'taxi wheels and lanterns hold on the climb',
  movingLandmarks(shibuyaCourseMap, [
    ['taxi wheel', 1480, 'frontWheelAngle'],
    ['shop lantern', 2650, 'lanternSwing'],
  ]),
);
