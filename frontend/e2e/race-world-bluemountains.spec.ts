// L2-064. Mist crosses the coffee road and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { blueMountainsCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the mist drifts across Roots Yard as its speakers pulse and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(blueMountainsCourseMap, 1510, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.yardMotion('mistPosition');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const cone = await worldRide.yardMotion('speakerDepth');
  await expect.poll(() => worldRide.yardMotion('speakerDepth')).not.toBe(cone);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillCone = await worldRide.yardMotion('speakerDepth');
  const held = await worldRide.yardMotion('mistPosition');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.yardMotion('mistPosition')).toBe(held);
  expect(await worldRide.yardMotion('speakerDepth')).toBe(stillCone);
  await race.resume.click();
  await expect.poll(() => worldRide.yardMotion('mistPosition')).not.toBe(held);
});
