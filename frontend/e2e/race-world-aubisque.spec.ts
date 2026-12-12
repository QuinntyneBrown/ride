// L2-064. A horse steps aside on the Litor balcony and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { aubisqueCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('a horse steps aside near the riding line and holds still on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(aubisqueCourseMap, 3150, { page, api, bluetooth, worldRide });
  const firstSun = await worldRide.cirqueSun();
  expect(firstSun).toBeGreaterThan(0);
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.horseLane();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await expect.poll(() => worldRide.cirqueSun()).not.toBe(firstSun);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const shade = await worldRide.cirqueSun();
  const held = await worldRide.horseLane();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.cirqueSun()).toBe(shade);
  expect(await worldRide.horseLane()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.horseLane()).not.toBe(held);
});
