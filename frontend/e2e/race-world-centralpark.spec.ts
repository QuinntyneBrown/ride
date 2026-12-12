// L2-064. Park Drive traffic follows the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { centralParkCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['hansom carriage', 80, 'horseStride'],
  ['club rider on Park Drive', 2000, 'clubDistance'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(centralParkCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.parkMotion(part);
    await expect.poll(() => worldRide.parkMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.parkMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.parkMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(held);
  });
}
