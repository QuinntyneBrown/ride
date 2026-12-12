// L2-065. The cloud banks and station buses follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { fujiCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['cloud bank below the road', 9840, 'cloudPosition'],
  ['visitor leaving the bus', 12910, 'visitorPosition'],
  ['fifth-station bus', 12910, 'shuttlePosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(fujiCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.fujiMotion(part)).not.toBeNull();
    const first = await worldRide.fujiMotion(part);
    await expect.poll(() => worldRide.fujiMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fujiMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fujiMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fujiMotion(part)).not.toBe(held);
  });
}
