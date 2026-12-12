// L2-065. The cows, postbus and valley clouds follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { furkaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['cow beside the lower road', 2460, 'cowHead'],
  ['yellow postbus', 12280, 'postbusPosition'],
  ['rising valley cloud', 14460, 'cloudHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(furkaCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.furkaMotion(part)).not.toBeNull();
    if (part === 'cloudHeight') {
      await expect
        .poll(async () => (await worldRide.furkaMotion('iceAboveLake')) ?? 0)
        .toBeGreaterThan(18);
    }
    if (part === 'postbusPosition') {
      await expect
        .poll(async () => (await worldRide.furkaMotion('postbusDistance')) ?? Infinity)
        .toBeLessThan(85);
    }
    const first = await worldRide.furkaMotion(part);
    await expect.poll(() => worldRide.furkaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.furkaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.furkaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.furkaMotion(part)).not.toBe(held);
  });
}
