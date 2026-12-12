// L2-064. Surf rolls onto the sandstone ledge and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { bondiCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('Sydney walkers share the boardwalk above moving surf and both hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(bondiCourseMap, 4450, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.coastalMotion('foamAdvance');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const stride = await worldRide.coastalMotion('walkerStride');
  await expect.poll(() => worldRide.coastalMotion('walkerStride')).not.toBe(stride);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillStride = await worldRide.coastalMotion('walkerStride');
  const held = await worldRide.coastalMotion('foamAdvance');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.coastalMotion('foamAdvance')).toBe(held);
  expect(await worldRide.coastalMotion('walkerStride')).toBe(stillStride);
  await race.resume.click();
  await expect.poll(() => worldRide.coastalMotion('foamAdvance')).not.toBe(held);
});
