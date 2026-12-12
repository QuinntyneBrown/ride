// L2-064. The Paihia ferry crosses the bay and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bayOfIslandsCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the ferry crosses Paihia wharf and holds position on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bayOfIslandsCourseMap, 330, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.ferryX();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await expect.poll(() => worldRide.eveningLight()).toBe(0);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.ferryX();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.ferryX()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.ferryX()).not.toBe(held);
  await worldRide.startAt(26700);
  await expect.poll(() => worldRide.eveningLight()).toBeGreaterThan(0.8);
});
