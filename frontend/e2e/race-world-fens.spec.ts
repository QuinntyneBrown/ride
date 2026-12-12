// L2-065. The turbine, dust and cloud shadow follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { fensCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['drainage district turbine', 7890, 'turbineAngle'],
  ['cloud bank', 80, 'cloudBearing'],
  ['crosswind dust', 5450, 'dustPosition'],
  ['cloud shadow', 10720, 'shadowOffset'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(fensCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.fenlandMotion(part)).not.toBeNull();
    const first = await worldRide.fenlandMotion(part);
    await expect.poll(() => worldRide.fenlandMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fenlandMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fenlandMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fenlandMotion(part)).not.toBe(held);
  });
}
