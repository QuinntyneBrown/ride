// L2-2182. Each moving landmark follows the ride clock while it is in view.
import { outbackCourseMap } from './fixtures/course';
import { movingLandmarks } from './fixtures/landmarks';
import { test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(outbackCourseMap, [
    ['Erldunda emu', 80, 'emuNod'],
    ['approaching road train', 1710, 'truckTravel'],
    ['road-train dust plume', 1710, 'dustDrift'],
    ['rotating wheel hubs', 1710, 'wheelTurn'],
    ['Bough Shed fan', 3620, 'shedFan'],
    ['wedge-tailed eagle', 5410, 'eagleTrack'],
    ['bank above the lookout', 5410, 'eagleBank'],
  ]),
);
