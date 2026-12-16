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

test(
  'the line 42 train and calf ears move with the ride clock',
  movingLandmarks(redouteCourseMap, [
    ['Regional train on the masonry arches', 230, 'trainTravel'],
    ['Calf beside the pasture gate', 5430, 'calfEar'],
  ]),
);

test(
  'the orange mitt and cardboard sign stop with the race',
  movingLandmarks(redouteCourseMap, [
    ['Cheering mitt by the motorhomes', 11640, 'mittWave'],
    ['Supporter sign above the painted lane', 12570, 'signTilt'],
  ]),
);
