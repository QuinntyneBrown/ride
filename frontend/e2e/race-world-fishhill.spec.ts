// L2-065. The beech leaves and sheep follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { fishhillCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Broadway Tower walker', 11370, 'walkerPosition'],
  ['beech canopy', 3720, 'leafAngle'],
  ['grazing sheep', 8630, 'sheepHead'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(fishhillCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.fishhillMotion(part)).not.toBeNull();
    const first = await worldRide.fishhillMotion(part);
    await expect.poll(() => worldRide.fishhillMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fishhillMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fishhillMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fishhillMotion(part)).not.toBe(held);
  });
}
