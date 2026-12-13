// Westminster (#2247). Each moving landmark follows the ride clock while it is in view.
import { westminsterRushCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(westminsterRushCourseMap, [
    ['red double-decker', 140, 'busTravel'],
    ['black London cab', 2380, 'cabTravel'],
    ['London Eye', 4620, 'wheelAngle'],
  ]),
);

test('Westminster traffic stays within the Low draw budget and holds for reduced motion', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(westminsterRushCourseMap, 140, { api, bluetooth, page, worldRide });
  for (const metres of [0, 140, 430, 2380, 4440, 4620]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls, 'draws at ' + metres).toBeLessThan(100);
    const pose = () =>
      Promise.all(
        ['busTravel', 'cabTravel', 'wheelAngle'].map((part) => worldRide.coursePose(part)),
      );
    const stopped = await pose();
    expect(stopped).not.toContain(null);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
    );
    expect(await pose()).toEqual(stopped);
  }
});
