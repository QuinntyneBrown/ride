// L2-065. The Silvaplana kites and Rhaetian train follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { engadinCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Silvaplana kite', 12820, 'kiteHeight'],
  ['Rhaetian train', 19360, 'trainPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(engadinCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.engadinMotion(part)).not.toBeNull();
    const first = await worldRide.engadinMotion(part);
    await expect.poll(() => worldRide.engadinMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.engadinMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.engadinMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.engadinMotion(part)).not.toBe(held);
  });
}

test('Sils shows the decorated village facades beside the rider', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(engadinCourseMap, 7440, { page, api, bluetooth, worldRide });

  await expect.poll(() => worldRide.engadinMotion('villageFronts')).toBeGreaterThan(0);
});
