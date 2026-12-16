// L2-2193. Hold each visible activity when the race pauses, including on lap two.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { prospectCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Long Meadow runner on lap two', 7440, 'runnerTravel'],
  ['meadow dog', 1240, 'dogTravel'],
  ['Lullwater swan', 5720, 'swanTravel'],
] as const) {
  test(
    `the ${actor} moves and holds still on pause`,
    movingLandmarks(prospectCourseMap, [[actor, metres, part]]),
  );
}

test(
  'the meadow disc and market scale follow play and pause',
  movingLandmarks(prospectCourseMap, [
    ['Disc above the meadow dog', 1240, 'discFlight'],
    ['Hanging produce pan on lap two', 10260, 'marketTilt'],
  ]),
);

test(
  'the pedal boat and cygnet move with the race',
  movingLandmarks(prospectCourseMap, [
    ['Blue pedal boat by the bridge', 5130, 'pedalBoatTravel'],
    ['Cygnet at the landing on lap two', 11920, 'cygnetTravel'],
  ]),
);

test('two circuits return to East Drive without resetting workout distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/prospect.course.json') && r.ok(),
  );
  await enterCourse(prospectCourseMap, 6200, { page, api, bluetooth, worldRide });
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
  expect(road.lengthMetres).toBeCloseTo(12400, 0);
  for (const station of [0, 1240, 2860, 4060, 5130, 5720]) {
    const offset = [0, 1, 2].map(
      (axis) => position(station + 6200, axis) - position(station, axis),
    );
    expect(Math.hypot(...offset)).toBeLessThan(0.15);
  }
});
