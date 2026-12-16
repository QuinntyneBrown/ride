// L2-2187. Exercise the moving landmarks and road shape from the saddle.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { penllechCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Harlech drizzle', 80, 'rainFall'],
  ['wall-top spectator', 11120, 'spectatorWave'],
  ['castle flag', 13680, 'flagFold'],
] as const) {
  test(
    `the ${actor} moves and holds still on pause`,
    movingLandmarks(penllechCourseMap, [[actor, metres, part]]),
  );
}

test(
  'the Cambrian train and tea shop sign follow play and pause',
  movingLandmarks(penllechCourseMap, [
    ['Cambrian Coast train', 80, 'trainTravel'],
    ['Stryd Fawr tea shop sign', 3420, 'teaSwing'],
  ]),
);

test(
  'the climb pennants and playground tyre move with the ride',
  movingLandmarks(penllechCourseMap, [
    ['Race pennants on the steep wall', 11120, 'raceFlutter'],
    ['Tyre swing below the bridge', 13680, 'tyreSwing'],
  ]),
);

test('the steep lane reaches 37.45% and turns left at the upper hairpin', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/penllech.course.json') && r.ok(),
  );
  await enterCourse(penllechCourseMap, 11120, { page, api, bluetooth, worldRide });
  const road = (await (await geometry).json()) as {
    startIndex: number;
    step: number;
    points: number[];
  };
  const delta = (d: number) => {
    const i = 3 * (road.startIndex + Math.round(d / road.step));
    return [
      road.points[i + 3]! - road.points[i]!,
      road.points[i + 4]! - road.points[i + 1]!,
      road.points[i + 5]! - road.points[i + 2]!,
    ] as const;
  };
  const [x, y, z] = delta(11120);
  expect((100 * y) / Math.hypot(x, z)).toBeCloseTo(37.45, 1);
  const before = delta(11192),
    after = delta(11228);
  const raw = Math.atan2(after[2], after[0]) - Math.atan2(before[2], before[0]);
  expect((Math.atan2(Math.sin(raw), Math.cos(raw)) * 180) / Math.PI).toBeLessThan(-130);
});
