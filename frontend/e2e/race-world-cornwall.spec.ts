// L2-065. The Cornish fishing boats and herring gulls follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { cornwallCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['moored fishing boat', 680, 'boatRoll'],
  ['herring gull', 1000, 'gullY'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(cornwallCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.harbourMotion(part);
    await expect.poll(() => worldRide.harbourMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.harbourMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.harbourMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.harbourMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.harbourMotion(part)).not.toBe(held);
  });
}
