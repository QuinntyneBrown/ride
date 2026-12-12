// L2-065. The Swaledale sheep and the fans’ flags follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { dalesCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Swaledale sheep', 14520, 'sheepX'],
  ['Yorkshire flag', 9120, 'flagTip'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(dalesCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.moorMotion(part);
    await expect.poll(() => worldRide.moorMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.moorMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.moorMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.moorMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.moorMotion(part)).not.toBe(held);
  });
}
