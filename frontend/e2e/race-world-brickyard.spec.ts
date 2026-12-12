// L2-064. The starter waves the chequered flag and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { brickyardCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the starter’s flag and infield balloons move with the race and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(brickyardCourseMap, 3960, { page, api, bluetooth, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.brickyardMotion('flagTip');
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const balloon = await worldRide.brickyardMotion('balloonHeight');
  await expect.poll(() => worldRide.brickyardMotion('balloonHeight')).not.toBe(balloon);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const stillBalloon = await worldRide.brickyardMotion('balloonHeight');
  const held = await worldRide.brickyardMotion('flagTip');
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.brickyardMotion('flagTip')).toBe(held);
  expect(await worldRide.brickyardMotion('balloonHeight')).toBe(stillBalloon);
  await race.resume.click();
  await expect.poll(() => worldRide.brickyardMotion('flagTip')).not.toBe(held);
});
