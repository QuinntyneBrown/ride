// L2-2186. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { pamplonaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterPamplona(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(pamplonaCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['Santo Domingo runner', 80, 'runnerStride'],
  ['Estafeta balcony scarf', 5020, 'scarfFold'],
  ['Telefónica confetti', 7170, 'confettiDrop'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterPamplona(metres, page, api, bluetooth, worldRide);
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

test('Calle Mercaderes turns right into Calle Estafeta', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const course = page.waitForResponse(
    (response) => response.url().endsWith('/courses/pamplona.course.json') && response.ok(),
  );
  await enterPamplona(3160, page, api, bluetooth, worldRide);
  const road = (await (await course).json()) as {
    startIndex: number;
    step: number;
    points: number[];
  };
  const bearing = (metres: number) => {
    const i = 3 * (road.startIndex + Math.round(metres / road.step));
    return Math.atan2(
      road.points[i + 5]! - road.points[i + 2]!,
      road.points[i + 3]! - road.points[i]!,
    );
  };
  const angle = bearing(3196) - bearing(3164);
  const degrees = (Math.atan2(Math.sin(angle), Math.cos(angle)) * 180) / Math.PI;
  expect(degrees).toBeGreaterThan(84);
  expect(degrees).toBeLessThan(96);
});
