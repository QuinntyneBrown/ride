// L2-064. Water drops into McWay Cove and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bigSurCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the waterfall drops into McWay Cove and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bigSurCourseMap, 5740, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.fallingWater();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const surf = await worldRide.surfCrest();
  await expect.poll(() => worldRide.surfCrest()).not.toBe(surf);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillSurf = await worldRide.surfCrest();
  const held = await worldRide.fallingWater();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.fallingWater()).toBe(held);
  expect(await worldRide.surfCrest()).toBe(stillSurf);
  await race.resume.click();
  await expect.poll(() => worldRide.fallingWater()).not.toBe(held);
});
