// L2-065. The Dubai dhow and observation wheel follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { dubaiCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Dubai dhow', 1650, 'dhowRoll'],
  ['Ain Dubai', 7760, 'wheelAngle'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(dubaiCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.marinaMotion(part)).not.toBeNull();
    const first = await worldRide.marinaMotion(part);
    await expect.poll(() => worldRide.marinaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.marinaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.marinaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.marinaMotion(part)).not.toBe(held);
  });
}
