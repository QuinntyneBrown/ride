// L2-064. The Ligurian fishing boats and walkers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { cinqueTerreCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['hiker at the Sentiero Azzurro crossing', 320, 'hikerX'],
  ['gozzo moored below Vernazza', 4040, 'boatRoll'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(cinqueTerreCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.ligurianMotion(part);
    await expect.poll(() => worldRide.ligurianMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.ligurianMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.ligurianMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.ligurianMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.ligurianMotion(part)).not.toBe(held);
  });
}
