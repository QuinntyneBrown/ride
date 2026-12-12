// L2-065. The Tour flags, spectators and high clouds follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { galibierCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['stream at Plan Lachat', 80, 'streamOffset'],
  ['Tour flag beside the pass road', 11520, 'flagAngle'],
  ['cheering spectator', 18420, 'spectatorHeight'],
  ['cloud over La Meije', 22360, 'cloudPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(galibierCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.galibierMotion(part)).not.toBeNull();
    const first = await worldRide.galibierMotion(part);
    await expect.poll(() => worldRide.galibierMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.galibierMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.galibierMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.galibierMotion(part)).not.toBe(held);
  });
}
