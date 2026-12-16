// L2-2189. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { playgroundCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';
import type { Page } from '@playwright/test';
import type { ApiFixture } from './fixtures/api';
import type { FakeBluetooth } from './fixtures/fake-bluetooth';
import type { WorldRideProbe } from './fixtures/world-ride-probe';

async function enterPark(
  metres: number,
  page: Page,
  api: ApiFixture,
  bluetooth: FakeBluetooth,
  worldRide: WorldRideProbe,
) {
  const race = await enterCourse(playgroundCourseMap, metres, { page, api, bluetooth, worldRide });
  return race;
}

for (const [actor, metres, part] of [
  ['playground swing on lap two', 3075, 'swingAngle'],
  ['splash terrace jet', 890, 'sprayHeight'],
  ['family promenade stroller', 1320, 'strollerTravel'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterPark(metres, page, api, bluetooth, worldRide);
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

test('five circuits return to the park gate without resetting workout distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const geometry = page.waitForResponse(
    (r) => r.url().endsWith('/courses/playground.course.json') && r.ok(),
  );
  await enterPark(2645, page, api, bluetooth, worldRide);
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
  for (const station of [0, 430, 890, 1320, 1850, 2300]) {
    for (let lap = 1; lap < 5; lap++) {
      const offset = [0, 1, 2].map(
        (axis) => position(station + lap * 2645, axis) - position(station, axis),
      );
      expect(Math.hypot(...offset)).toBeLessThan(0.15);
    }
  }
});

test(
  'more park activity moves and holds still on pause',
  movingLandmarks(playgroundCourseMap, [
    ['mallard on the pond', 1850, 'duckLane'],
    ['kite over the meadow', 2300, 'kiteSway'],
    ['water wheel', 890, 'wheelAngle'],
    ['tilting water bucket', 890, 'bucketAngle'],
    ['runner at the splash pad', 890, 'splashStride'],
    ['spoked stroller wheels', 1320, 'rearWheelAngle'],
    ['scooter kick', 1320, 'pushAngle'],
    ['flower wheels at the gate', 80, 'pinwheelAngle'],
    ['roundabout by the bridge', 430, 'roundaboutAngle'],
  ]),
);
