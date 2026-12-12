// L2-065. The docklands ferry and umbrella walkers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { docklandsCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['docklands ferry', 8250, 'ferryRoll'],
  ['warehouse promenade walker', 1320, 'walkerZ'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(docklandsCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.quayMotion(part)).not.toBeNull();
    const first = await worldRide.quayMotion(part);
    await expect.poll(() => worldRide.quayMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.quayMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.quayMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.quayMotion(part)).not.toBe(held);
  });
}
