// L2-064. The cruise boat passes the promenade and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bundCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the Huangpu cruise boat and promenade tourists move with the race and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bundCourseMap, 810, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.bundMotion('boatPosition');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const tourist = await worldRide.bundMotion('touristPosition');
  await expect.poll(() => worldRide.bundMotion('touristPosition')).not.toBe(tourist);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const heldTourist = await worldRide.bundMotion('touristPosition');
  const held = await worldRide.bundMotion('boatPosition');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.bundMotion('boatPosition')).toBe(held);
  expect(await worldRide.bundMotion('touristPosition')).toBe(heldTourist);
  await race.resume.click();
  await expect.poll(() => worldRide.bundMotion('boatPosition')).not.toBe(held);
});
