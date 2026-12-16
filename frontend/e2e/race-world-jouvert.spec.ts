// L2-2145. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { jouvertCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterBand(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(jouvertCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['Frederick Street music truck', 2680, 'speakerTruck'],
  ['blue devil chain', 1430, 'chainSwing'],
  ['wheeled steelpan band', 3670, 'panMallet'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterBand(metres, page, api, bluetooth, worldRide);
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

for (const [metres, sprint] of [
  [2540, false],
  [2740, true],
] as const) {
  test(`Frederick Street leaves the rider a ${sprint ? 'sprint' : 'recovery'} gap`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await enterBand(metres, page, api, bluetooth, worldRide);
    const clearance = expect.poll(() => worldRide.coursePose('crowdClearance'));
    if (sprint) await clearance.toBeGreaterThan(2.7);
    else await clearance.toBeLessThan(2.3);
  });
}

test(
  'Mas moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jouvertCourseMap, [
    ['gallery valance', 80, 'frederickHem'],
    ['biscuit tin drummer', 1430, 'biscuitStick'],
  ]),
);

test(
  'Music moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jouvertCourseMap, [
    ['truck hub', 2680, 'socaHub'],
    ['second pan mallet', 3670, 'tenorStrike'],
  ]),
);

test(
  'Daybreak moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jouvertCourseMap, [
    ['Trinidad and Tobago flag', 4820, 'parliamentTip'],
    ['birds above the promenade', 5930, 'dawnWing'],
  ]),
);
