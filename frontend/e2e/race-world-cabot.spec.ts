// L2-064. Grazing wildlife and the fishing harbour follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { cabotCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['plateau moose', 10460, 'moosePitch'],
  ['Pleasant Bay boat', 24460, 'boatHeel'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(cabotCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.cabotMotion(part);
    await expect.poll(() => worldRide.cabotMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.cabotMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.cabotMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.cabotMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.cabotMotion(part)).not.toBe(held);
  });
}
