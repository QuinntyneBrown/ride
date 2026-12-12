// L2-2173. Each moving landmark follows the ride clock while it is in view.
import { murDeHuyCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(murDeHuyCourseMap, [
    ['climbing cyclist', 2340, 'climberPedal'],
    ['Belgian flag', 4810, 'flagWave'],
    ['summit spectator', 10820, 'fanClap'],
  ]),
);
