// L2-064. The colour guard waves a Progress Pride flag and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { brightonCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the Pride flag and seafront float move with the race and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(brightonCourseMap, 850, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.brightonMotion('bannerTip');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const float = await worldRide.brightonMotion('floatPosition');
  await expect.poll(() => worldRide.brightonMotion('floatPosition')).not.toBe(float);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const heldFloat = await worldRide.brightonMotion('floatPosition');
  const held = await worldRide.brightonMotion('bannerTip');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.brightonMotion('bannerTip')).toBe(held);
  expect(await worldRide.brightonMotion('floatPosition')).toBe(heldFloat);
  await race.resume.click();
  await expect.poll(() => worldRide.brightonMotion('bannerTip')).not.toBe(held);
});
