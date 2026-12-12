// Col du Tourmalet (#2233). Each moving landmark follows the ride clock while it is in view.
import { tourmaletCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tourmaletCourseMap, [
    ['Tourmalet devil', 2170, 'devilStride'],
    ['Basque roadside flag', 8640, 'flagWave'],
    ['La Mongie lift chair', 140, 'chairTravel'],
  ]),
);
