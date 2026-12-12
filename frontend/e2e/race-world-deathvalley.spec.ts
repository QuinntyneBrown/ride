// L2-065. The Death Valley mirage and soaring ravens follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { deathValleyCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Badwater mirage', 2200, 'mirageOpacity'],
  ['Furnace Creek raven', 9010, 'ravenHeading'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(deathValleyCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.desertMotion(part);
    await expect.poll(() => worldRide.desertMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.desertMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.desertMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.desertMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.desertMotion(part)).not.toBe(held);
  });
}
