// L2-064. The Lake Como ferries and hydrofoils follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { comoCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['car ferry leaving Tremezzo', 2210, 'ferryX'],
  ['hydrofoil at Varenna', 10610, 'foilX'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(comoCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.comoMotion(part);
    await expect.poll(() => worldRide.comoMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.comoMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.comoMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.comoMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.comoMotion(part)).not.toBe(held);
  });
}
