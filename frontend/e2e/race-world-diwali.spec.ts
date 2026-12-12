// L2-065. The Marine Drive taxi and fireworks follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { diwaliCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Marine Drive taxi', 1260, 'taxiZ'],
  ['Diwali firework', 6420, 'sparkY'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(diwaliCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.festivalMotion(part)).not.toBeNull();
    const first = await worldRide.festivalMotion(part);
    await expect.poll(() => worldRide.festivalMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.festivalMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.festivalMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.festivalMotion(part)).not.toBe(held);
  });
}
