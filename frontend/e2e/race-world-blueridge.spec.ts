// L2-064. The mill wheel turns beside the pond and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { blueRidgeCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('Mabry Mill turns beside the pond and the valley mist holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(blueRidgeCourseMap, 6155, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.millMotion('paddleHeight');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const mist = await worldRide.millMotion('valleyMist');
  await expect.poll(() => worldRide.millMotion('valleyMist')).not.toBe(mist);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillMist = await worldRide.millMotion('valleyMist');
  const held = await worldRide.millMotion('paddleHeight');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.millMotion('paddleHeight')).toBe(held);
  expect(await worldRide.millMotion('valleyMist')).toBe(stillMist);
  await race.resume.click();
  await expect.poll(() => worldRide.millMotion('paddleHeight')).not.toBe(held);
});
