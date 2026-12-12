// L2-064. The jungle parrots and travelling visitors follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { chichenCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['parrot over the sacbé', 80, 'wingAngle'],
  ['visitor near the colonnade', 7260, 'walkerX'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(chichenCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.chichenMotion(part);
    await expect.poll(() => worldRide.chichenMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.chichenMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.chichenMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.chichenMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.chichenMotion(part)).not.toBe(held);
  });
}
