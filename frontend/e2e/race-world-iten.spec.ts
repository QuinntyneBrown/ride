// L2-2142. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { itenCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Iten training group', 2840, 'runnerStride'],
  ['boda-boda in Iten town', 12810, 'motorbikePosition'],
  ['grazing cattle on the highland farm', 5610, 'grazingHead'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(itenCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.itenDetail(part)).not.toBeNull();
    const first = await worldRide.itenDetail(part);
    await expect.poll(() => worldRide.itenDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.itenDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.itenDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.itenDetail(part)).not.toBe(held);
  });
}
