// L2-2196. Each moving landmark follows the ride clock while it is in view.
import { quebecCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'the funicular, shop sign, terrace flag and ferry move and hold on pause',
  movingLandmarks(quebecCourseMap, [
    ['first funicular car', 1080, 'funicularRise'],
    ['second funicular car on lap two', 7692.5, 'funicularReturn'],
    ['Petit-Champlain shop sign on lap two', 7692.5, 'shopSignSwing'],
    ['terrace flag', 4630, 'flagFold'],
    ['river ferry', 4630, 'ferryTravel'],
  ]),
);

test('reduced motion holds both funicular cars and the hanging sign', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(quebecCourseMap, 1080, { page, api, bluetooth, worldRide });
  const poses = () =>
    Promise.all(
      ['funicularRise', 'funicularReturn', 'shopSignSwing'].map((part) =>
        worldRide.coursePose(part),
      ),
    );
  await expect.poll(poses).not.toContain(null);
  const held = await poses();
  await page.evaluate(
    () =>
      new Promise<void>((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
  );
  expect(await poses()).toEqual(held);
});

test('two circuits return to Place Royale without resetting workout distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/quebec.course.json') && r.ok(),
  );
  await enterCourse(quebecCourseMap, 6612.5, { page, api, bluetooth, worldRide });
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
  expect(road.lengthMetres).toBeCloseTo(13225, 0);
  for (const station of [0, 1080, 2260, 3390, 4630, 5557.5]) {
    const offset = [0, 1, 2].map(
      (axis) => position(station + 6612.5, axis) - position(station, axis),
    );
    expect(Math.hypot(...offset)).toBeLessThan(0.15);
  }
});
