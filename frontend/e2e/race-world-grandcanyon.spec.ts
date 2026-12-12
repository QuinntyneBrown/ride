// L2-065. The park shuttle and the cloud shadows follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { grandcanyonCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['shuttle entering Navajo Point', 10160, 'shuttleMetres'],
  ['cloud shadow over Moran Point', 4480, 'cloudShadow'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(grandcanyonCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBeNull();
    const first = await worldRide.grandcanyonMotion(part);
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.grandcanyonMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.grandcanyonMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Colorado River at Lipan Point', 7220, 'riverX'],
  ['Grandview temple', 2050, 'templeX'],
  ['Desert View Watchtower', 13240, 'towerX'],
] as const) {
  test('the rim approach frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(grandcanyonCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect
      .poll(async () => Math.abs((await worldRide.grandcanyonMotion(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}
