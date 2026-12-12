// L2-064. The club bunch changes its working line and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { beachRoadCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('a club cyclist rotates through the working line and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(beachRoadCourseMap, 1650, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.clubLane();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await expect.poll(() => worldRide.eveningLight()).toBe(0);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.clubLane();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.clubLane()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.clubLane()).not.toBe(held);
  await worldRide.startAt(18660);
  await expect.poll(() => worldRide.eveningLight()).toBeGreaterThan(0.8);
});
