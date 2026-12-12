// L2-064. A crosswind echelon rides along the quays on the race clock.
import { enterCourse } from './fixtures/landmarks';
import { antwerpCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('an echelon moves up the Scheldt quay and holds its position on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(antwerpCourseMap, 0, { api, bluetooth, page, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.echelonLeaderX();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.4);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.echelonLeaderX();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.echelonLeaderX()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.echelonLeaderX()).not.toBe(held);
});
