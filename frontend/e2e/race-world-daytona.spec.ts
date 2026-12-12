// L2-065. The Daytona beach traffic and boardwalk gondolas follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { daytonaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['beach pickup', 710, 'pickupZ'],
  ['boardwalk gondola', 3770, 'gondolaY'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(daytonaCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.beachMotion(part);
    await expect.poll(() => worldRide.beachMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.beachMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.beachMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.beachMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.beachMotion(part)).not.toBe(held);
  });
}
