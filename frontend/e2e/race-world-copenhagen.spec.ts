// L2-065. The Copenhagen cargo cyclists and green-wave markers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { copenhagenCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['cargo cyclist pedal', 680, 'cargoPedalY'],
  ['green wave of junction LEDs', 120, 'markerCount'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(copenhagenCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.commuterMotion(part);
    await expect.poll(() => worldRide.commuterMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.commuterMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.commuterMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.commuterMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.commuterMotion(part)).not.toBe(held);
  });
}
