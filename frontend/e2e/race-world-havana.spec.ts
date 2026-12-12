// L2-2136. Atlantic breakers and Malecón traffic follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { havanaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['breaker across the seawall', 4380, 'breaker'],
  ['almendrón on the seafront', 3040, 'taxiMetres'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(havanaCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.maleconDetail(part)).not.toBeNull();
    const first = await worldRide.maleconDetail(part);
    await expect.poll(() => worldRide.maleconDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.maleconDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.maleconDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.maleconDetail(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['twin towers of Hotel Nacional', 1450, 'hotelX'],
  ['El Morro lighthouse', 8640, 'morroX'],
] as const) {
  test('the Malecón frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(havanaCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.maleconDetail(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}
