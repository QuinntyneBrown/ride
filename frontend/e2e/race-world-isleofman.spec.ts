// L2-2141. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { isleofmanCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['mountain tram at the Bungalow', 3540, 'tramPosition'],
  ['marshal flag outside Creg-ny-Baa', 6100, 'flagAngle'],
  ['sunbreak above the Irish Sea', 7410, 'sunbreak'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(isleofmanCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBeNull();
    const first = await worldRide.mountainDetail(part);
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.mountainDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.mountainDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBe(held);
  });
}
