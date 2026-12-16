// L2-2190. Each moving landmark follows the ride clock while it is in view.
import { poggioCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'The Poggio moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(poggioCourseMap, [
    ['Sanremo regatta', 80, 'regattaReach'],
    ['Aurelia whitewash', 1840, 'surfRise'],
    ['summit tricolore', 7150, 'summitFold'],
    ['Via Roma clock', 11410, 'finishSeconds'],
    ['Via Roma pennant', 11410, 'finishFold'],
  ]),
);

test('The Poggio holds the regatta and Via Roma clock with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(poggioCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'regattaReach'],
    [11410, 'finishSeconds'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(part);
    await expect.poll(pose).not.toBeNull();
    const held = await pose();
    // Sample across a whole display tick, even if the first reading lands at the start of a second.
    await page.evaluate(
      () =>
        new Promise<void>((done) => {
          const start = performance.now();
          function next(now: number) {
            if (now - start > 1000) done();
            else requestAnimationFrame(next);
          }
          requestAnimationFrame(next);
        }),
    );
    expect(await pose()).toBe(held);
  }
});
