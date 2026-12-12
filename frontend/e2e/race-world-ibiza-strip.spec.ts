// L2-2138. The dancer, yacht, festoons and booth beams follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { ibizaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['dancer at the DJ terrace', 3060, 'armTilt'],
  ['anchored sailboat at Caló des Moro', 960, 'hullRoll'],
  ['festoon over the promenade', 7420, 'cableSway'],
  ['beam above the DJ booth', 3060, 'beamYaw'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(ibizaCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.stripDetail(part)).not.toBeNull();
    const first = await worldRide.stripDetail(part);
    await expect.poll(() => worldRide.stripDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.stripDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.stripDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.stripDetail(part)).not.toBe(held);
  });
}
