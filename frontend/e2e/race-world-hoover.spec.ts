// L2-2137. The crest visitor and road shimmer follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { hooverCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['visitor walking along the crest', 4910, 'visitorMetres'],
  ['shimmer over the exposed lake road', 10630, 'heatPhase'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(hooverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBeNull();
    const first = await worldRide.hooverDetail(part);
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.hooverDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.hooverDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['downstream bypass arch', 4340, 'archX'],
  ['intake tower crown', 4910, 'intakeX'],
] as const) {
  test('the dam road frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(hooverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.hooverDetail(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}
