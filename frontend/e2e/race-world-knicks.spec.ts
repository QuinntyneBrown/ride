// L2-2148. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { knicksCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterParade(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(knicksCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['Broadway championship float', 1420, 'paradeFloatStation'],
  ['open-top Broadway bus', 3880, 'paradeBusStation'],
  ['Canyon of Heroes ticker tape', 3890, 'tickerHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterParade(metres, page, api, bluetooth, worldRide);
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

test('the Broadway championship float advances continuously at parade pace', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await enterParade(1420, page, api, bluetooth, worldRide);
  await expect.poll(() => worldRide.broadwayFloat()).not.toBeNull();
  const from = (await worldRide.broadwayFloat())!;
  // The entire trailer must be in front of the rider, even just after joining.
  expect(from.station).toBeGreaterThan(1426);
  await expect
    .poll(async () => (await worldRide.broadwayFloat())?.seconds ?? -1)
    .toBeGreaterThan(from.seconds + 0.18);
  const to = (await worldRide.broadwayFloat())!;
  expect(to.station - from.station).toBeCloseTo((to.seconds - from.seconds) * 2.2, 3);
});

test(
  'Parade moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(knicksCourseMap, [
    ['Bowling Green flag', 80, 'bowlingGreenFlag'],
    ['tractor wheel', 1420, 'floatWheelAngle'],
  ]),
);

test(
  'Wall Street moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(knicksCourseMap, [
    ['Trinity clock', 2650, 'trinityClockHand'],
    ['upper-deck fan', 3880, 'busWave'],
  ]),
);

test(
  'City Hall moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(knicksCourseMap, [
    ['Fulton Street pennant', 5270, 'fultonPennant'],
    ['park fountain', 6690, 'parkSpray'],
  ]),
);
