// L2-2173. Each moving landmark follows the ride clock while it is in view.
import { murDeHuyCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(murDeHuyCourseMap, [
    ['club rider on the lower terraces', 80, 'climberPedal'],
    ['climbing cyclist', 2340, 'climberPedal'],
    ['Belgian flag', 4810, 'flagWave'],
    ['cable car above the Meuse', 6530, 'cabinTravel'],
    ['river launch', 6530, 'launchTravel'],
    ['climber under the canopy', 8800, 'climberPedal'],
    ['arrival clock', 10820, 'finishTime'],
    ['summit spectator', 10820, 'fanClap'],
  ]),
);
