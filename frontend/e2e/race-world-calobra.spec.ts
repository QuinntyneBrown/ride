// L2-064. The coach and the training camp follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { calobraCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['gorge training pack', 1350, 'packDistance'],
  ['tour coach at the knot', 9860, 'coachDistance'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(calobraCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.calobraMotion(part);
    await expect.poll(() => worldRide.calobraMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.calobraMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.calobraMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.calobraMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.calobraMotion(part)).not.toBe(held);
  });
}
