// L2-064. The Chicago L and rising steam follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { chicagoCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['silver L train above Wabash', 220, 'trainX'],
  ['steam over the Loop grate', 1130, 'steamHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(chicagoCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.chicagoMotion(part);
    await expect.poll(() => worldRide.chicagoMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.chicagoMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.chicagoMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.chicagoMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.chicagoMotion(part)).not.toBe(held);
  });
}
