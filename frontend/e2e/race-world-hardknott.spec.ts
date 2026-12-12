// L2-2135. The Herdwick sheep and low cloud on the fells follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { hardknottCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Herdwick ewe on the verge', 5280, 'grazing'],
  ['Herdwick crossing the lane', 5280, 'crossing'],
  ['mist on the upper fell', 7420, 'fellMist'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(hardknottCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.fellDetail(part)).not.toBeNull();
    const first = await worldRide.fellDetail(part);
    await expect.poll(() => worldRide.fellDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fellDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fellDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fellDetail(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Roman fort gateway', 3260, 'fortX'],
  ['30% warning sign', 80, 'signX'],
] as const) {
  test('the lane frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(hardknottCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.fellDetail(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}
