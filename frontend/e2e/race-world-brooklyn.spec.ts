// L2-064. The yellow cab crosses the lower deck and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { brooklynCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('bridge traffic and the East River ferry move with the race and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(brooklynCourseMap, 1530, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.brooklynMotion('cabPosition');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const ferry = await worldRide.brooklynMotion('ferryPosition');
  await expect.poll(() => worldRide.brooklynMotion('ferryPosition')).not.toBe(ferry);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillFerry = await worldRide.brooklynMotion('ferryPosition');
  const held = await worldRide.brooklynMotion('cabPosition');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.brooklynMotion('cabPosition')).toBe(held);
  expect(await worldRide.brooklynMotion('ferryPosition')).toBe(stillFerry);
  await race.resume.click();
  await expect.poll(() => worldRide.brooklynMotion('cabPosition')).not.toBe(held);
});
