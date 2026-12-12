// L2-064. Sea spray rises beside the causeway and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { atlanticRoadCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the breaking swell throws spray above the wet rocks and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(atlanticRoadCourseMap, 962, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.sprayHeight();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.sprayHeight();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.sprayHeight()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.sprayHeight()).not.toBe(held);
});
