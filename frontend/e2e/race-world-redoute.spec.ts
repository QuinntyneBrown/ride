// L2-2197. Each moving landmark follows the ride clock while it is in view.
import { redouteCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(redouteCourseMap, [
    ['Belgian roadside flag', 12570, 'flagWave'],
    ['Amblève pasture cow', 5430, 'cowGraze'],
    ['E25 team car', 13390, 'teamCarTravel'],
  ]),
);
