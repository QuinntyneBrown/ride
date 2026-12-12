// L2-064. The ski lift and the grazing herd follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { campolongoCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['chairlift above the piste', 5120, 'chairDistance'],
  ['cow in the pass meadow', 6420, 'cowPitch'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(campolongoCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.campolongoMotion(part);
    await expect.poll(() => worldRide.campolongoMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.campolongoMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.campolongoMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.campolongoMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.campolongoMotion(part)).not.toBe(held);
  });
}
