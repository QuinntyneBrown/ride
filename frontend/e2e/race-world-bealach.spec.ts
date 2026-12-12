// L2-064. A sheep steps aside on the Applecross road and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bealachCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('a sheep steps aside near the riding line and holds still on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bealachCourseMap, 3120, { page, api, bluetooth, worldRide });
  const firstSun = await worldRide.highlandSun();
  expect(firstSun).toBeGreaterThan(0);
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.sheepLane();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await expect.poll(() => worldRide.highlandSun()).not.toBe(firstSun);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const shade = await worldRide.highlandSun();
  const held = await worldRide.sheepLane();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.highlandSun()).toBe(shade);
  expect(await worldRide.sheepLane()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.sheepLane()).not.toBe(held);
});
