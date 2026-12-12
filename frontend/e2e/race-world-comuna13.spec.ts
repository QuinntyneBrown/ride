// L2-064. The The Medellín crews and escalator passengers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { comuna13CourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['dancer on the terrace', 2820, 'dancerY'],
  ['passenger climbing to the landing', 1540, 'passengerY'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(comuna13CourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.comunaMotion(part);
    await expect.poll(() => worldRide.comunaMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.comunaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.comunaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.comunaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.comunaMotion(part)).not.toBe(held);
  });
}
