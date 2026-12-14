// L2-2198. Each moving landmark follows the ride clock while it is in view.
import { romeCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(romeCourseMap, [
    ['Photograph at Constantine’s arch', 1370, 'phoneLift'],
    ['Leaning round the service road', 2210, 'scooterBank'],
    ['Starlings over the avenue', 910, 'flockHeight'],
    ['Guide pointing into the arcade', 11150, 'guideHand'],
    ['Vittoriano flag', 80, 'tricolourTip'],
    ['Parade rider on the second lap', 5074, 'pedalHeight'],
    ['Market violinist', 520, 'bowPosition'],
    ['Forum guide on lap three', 11150, 'guideUmbrella'],
    ['Palatine Vespa', 2210, 'vespaTravel'],
    ['San Gregorio taxi', 2210, 'taxiTravel'],
  ]),
);

test('three circuits return to Piazza Venezia without resetting workout distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/rome.course.json') && r.ok(),
  );
  await enterCourse(romeCourseMap, 14980.8333333333 / 3, { page, api, bluetooth, worldRide });
  const road = (await (await geometry).json()) as {
    lengthMetres: number;
    startIndex: number;
    step: number;
    points: number[];
  };
  const position = (metres: number, axis: number) => {
    const station = metres / road.step + road.startIndex;
    const start = Math.floor(station) * 3 + axis;
    return road.points[start]! + (road.points[start + 3]! - road.points[start]!) * (station % 1);
  };
  expect(road.lengthMetres).toBeCloseTo(14980.8333333333, 0);
  for (const station of [80, 520, 910, 1370, 2210, 3800]) {
    for (const lap of [1, 2]) {
      const offset = [0, 1, 2].map(
        (axis) => position(station + lap * (14980.8333333333 / 3), axis) - position(station, axis),
      );
      expect(Math.hypot(...offset)).toBeLessThan(0.15);
    }
  }
});
