// L2-064. The live guitarist at the festival plays and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { austinCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the stage guitarist strums through the festival and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(austinCourseMap, 640, { page, api, bluetooth, worldRide });
  let lowest = Infinity;
  let highest = -Infinity;
  await expect
    .poll(
      async () => {
        const metres = await worldRide.guitarHand();
        if (metres !== null) {
          lowest = Math.min(lowest, metres);
          highest = Math.max(highest, metres);
        }
        return highest - lowest;
      },
      { intervals: [32] },
    )
    .toBeGreaterThan(0.09);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const held = await worldRide.guitarHand();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.guitarHand()).toBe(held);
  await race.resume.click();
  await expect.poll(() => worldRide.guitarHand()).not.toBe(held);
});
