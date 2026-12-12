// L2-064. A white breaker crosses the reef and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bathshebaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the Soup Bowl crest rolls over the reef and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bathshebaCourseMap, 1225, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.reefCrest();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.reefCrest();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.reefCrest()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.reefCrest()).not.toBe(held);
});
