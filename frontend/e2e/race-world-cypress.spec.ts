// L2-065. The Cypress Mountain training riders and ski chairs follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { cypressCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['climbing cyclist', 5510, 'climberX'],
  ['Lions Express chair', 17925, 'chairX'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(cypressCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.mountainMotion(part);
    await expect.poll(() => worldRide.mountainMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.mountainMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.mountainMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.mountainMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.mountainMotion(part)).not.toBe(held);
  });
}
