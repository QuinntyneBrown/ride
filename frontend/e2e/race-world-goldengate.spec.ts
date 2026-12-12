// L2-065. The grazing herd and the model yachts follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { goldengateCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['skater on the lakeside path', 3040, 'skateWheel'],
  ['bison grazing in the paddock', 4020, 'bisonHead'],
  ['model yacht sailing on Spreckels Lake', 3040, 'sailPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(goldengateCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.parkTreeCrowns()).toBeGreaterThan(0);
    await expect.poll(() => worldRide.goldengateMotion(part)).not.toBeNull();
    const first = await worldRide.goldengateMotion(part);
    await expect.poll(() => worldRide.goldengateMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.goldengateMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.goldengateMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.goldengateMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Conservatory of Flowers', 80, 'glassX'],
  ['Dutch Windmill', 5550, 'millX'],
  ['Ocean Beach breakers', 6220, 'surfX'],
] as const) {
  test('the approach frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(goldengateCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect
      .poll(async () => Math.abs((await worldRide.goldengateMotion(point)) ?? Infinity))
      .toBeLessThan(0.47);
  });
}
