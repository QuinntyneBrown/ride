// L2-065. The cyclists, grazing cows and cumulus follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { gardenaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['cow in the larch meadow', 1440, 'cowHead'],
  ['Bike Day cyclist', 5430, 'cyclistPosition'],
  ['cloud above the Cir spires', 7130, 'cloudPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(gardenaCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.gardenaMotion(part)).not.toBeNull();
    if (part === 'cyclistPosition') {
      await expect
        .poll(async () => (await worldRide.gardenaMotion('nearestRider')) ?? Infinity)
        .toBeLessThan(50);
    }
    const first = await worldRide.gardenaMotion(part);
    await expect.poll(() => worldRide.gardenaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.gardenaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.gardenaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.gardenaMotion(part)).not.toBe(held);
  });
}
