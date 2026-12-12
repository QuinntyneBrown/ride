// L2-064. The crew pushes a streamliner down the staging lane and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bonnevilleCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the Speed Week push car and the heat shimmer move with the race and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bonnevilleCourseMap, 676, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.saltMotion('pushCarPosition');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const mirage = await worldRide.saltMotion('mirageHeight');
  await expect.poll(() => worldRide.saltMotion('mirageHeight')).not.toBe(mirage);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillMirage = await worldRide.saltMotion('mirageHeight');
  const held = await worldRide.saltMotion('pushCarPosition');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.saltMotion('pushCarPosition')).toBe(held);
  expect(await worldRide.saltMotion('mirageHeight')).toBe(stillMirage);
  await race.resume.click();
  await expect.poll(() => worldRide.saltMotion('pushCarPosition')).not.toBe(held);
});
