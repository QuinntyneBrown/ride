// L2-2201. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { sambadromeCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterSambadrome(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(sambadromeCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['feathered ala', 210, 'dancerStep'],
  ['bateria surdo', 2340, 'surdoMallet'],
  ['porta-bandeira', 4290, 'bannerTurn'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterSambadrome(metres, page, api, bluetooth, worldRide);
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

test(
  'the baiana and macaw turn with the ride clock',
  movingLandmarks(sambadromeCourseMap, [
    ['spinning baiana', 210, 'skirtSpin'],
    ['blue and gold macaw', 340, 'macawLift'],
  ]),
);

test(
  'the surdo palm and mestre-sala salute stop on pause',
  movingLandmarks(sambadromeCourseMap, [
    ['surdo damping hand', 2340, 'surdoPalm'],
    ['mestre-sala presenting the flag', 4290, 'escortSalute'],
  ]),
);

test('four 700 metre parade passes share the Apoteose finish', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/sambadrome.course.json') && r.ok(),
  );
  await enterSambadrome(6250, page, api, bluetooth, worldRide);
  const road = (await (await geometry).json()) as {
    lengthMetres: number;
    startIndex: number;
    step: number;
    points: number[];
  };
  const position = (d: number, axis: number) => {
    const at = road.startIndex + d / road.step,
      i = Math.floor(at) * 3 + axis;
    return road.points[i]! + (road.points[i + 3]! - road.points[i]!) * (at % 1);
  };
  expect(road.lengthMetres).toBe(6300);
  for (const pass of [1, 2, 3]) {
    for (const station of [0, 210, 340, 570, 700]) {
      const delta = [0, 1, 2].map(
        (axis) => position((pass * 5600) / 3 + station, axis) - position(station, axis),
      );
      expect(Math.hypot(...delta)).toBeLessThan(0.15);
    }
  }
});
