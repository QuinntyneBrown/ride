// L2-2196. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { quebecCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterQuebec(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(quebecCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['Petit-Champlain shop sign on lap two', 7692.5, 'shopSignSwing'],
  ['terrace flag', 4630, 'flagFold'],
  ['river ferry', 4630, 'ferryTravel'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterQuebec(metres, page, api, bluetooth, worldRide);
    await expect.poll(() => worldRide.coursePose(part)).not.toBeNull();
    const first = await worldRide.coursePose(part);
    await expect.poll(() => worldRide.coursePose(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.coursePose(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.coursePose(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.coursePose(part)).not.toBe(held);
  });
}

test('two circuits return to Place Royale without resetting workout distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/quebec.course.json') && r.ok(),
  );
  await enterQuebec(6612.5, page, api, bluetooth, worldRide);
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
