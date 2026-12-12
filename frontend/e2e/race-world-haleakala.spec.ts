// L2-065. Kula grazing horses and the cloud belt follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { haleakalaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['grazing horse at the Kula ranch', 5940, 'grazing'],
  ['trade wind across the summit cloud', 11490, 'tradeWind'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(haleakalaCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.haleakalaMotion(part)).not.toBeNull();
    const first = await worldRide.haleakalaMotion(part);
    await expect.poll(() => worldRide.haleakalaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.haleakalaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.haleakalaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.haleakalaMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['solar telescope', 15480, 'towerX'],
  ['flowering silversword', 13440, 'rosetteX'],
] as const) {
  test('the summit road frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(haleakalaCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.haleakalaMotion(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}
