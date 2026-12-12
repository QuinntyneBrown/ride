// L2-065. The Val Gardena cabin follows the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { dolomitesCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the Val Gardena gondola travels above the road, holds on pause and resumes', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(dolomitesCourseMap, 15100, { page, api, bluetooth, worldRide });

  await expect.poll(() => worldRide.cabinHeight()).not.toBeNull();
  const first = await worldRide.cabinHeight();
  await expect.poll(() => worldRide.cabinHeight()).not.toBe(first);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.cabinHeight();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.cabinHeight()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.cabinHeight()).not.toBe(held);
});
