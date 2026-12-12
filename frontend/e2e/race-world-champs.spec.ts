// L2-064. The Paris peloton and flags follows the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { champsCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['tricolore on the avenue', 80, 'flagAngle'],
  ['sprinter in the final 300 metres', 10260, 'sprintLane'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(champsCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.champsMotion(part);
    await expect.poll(() => worldRide.champsMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.champsMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.champsMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.champsMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.champsMotion(part)).not.toBe(held);
  });
}
