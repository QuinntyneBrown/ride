// L2-2217. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { stelvioCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterStelvio(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(stelvioCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['Trafoi climber', 100, 'climberCrank'],
  ['Stelvio motorbike', 1570, 'motorbikeLean'],
  ['Stelvio camper', 5210, 'camperWheel'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterStelvio(metres, page, api, bluetooth, worldRide);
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

for (const [metres, number] of [
  [100, 48],
  [8048, 1],
] as const) {
  test(`the approach shows Tornante ${number} on its road sign`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await enterStelvio(metres, page, api, bluetooth, worldRide);
    await expect.poll(() => worldRide.coursePose('tornanteNumber')).toBe(number);
  });
}

test(
  'Stelvio flags and cable car follow the ride clock from Trafoi to the pass',
  movingLandmarks(stelvioCourseMap, [
    ['Bella Vista flag', 100, 'trafoiFlag'],
    ['Giro supporters', 6730, 'giroTricolore'],
    ['Trincerone cable car', 8050, 'trinceroneCabin'],
  ]),
);
