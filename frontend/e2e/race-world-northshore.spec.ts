// L2-2175. Each moving landmark follows the ride clock while it is in view.
import { northShoreCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'North Shore moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(northShoreCourseMap, [
    ['Waimea breaker', 2860, 'waveCrest'],
    ['Pipeline surfer', 4490, 'surferStride'],
    ['shrimp truck customer', 8490, 'queueTurn'],
  ]),
);

test(
  'North Shore pauses the fruit scale, paddle stroke and breaking wave',
  movingLandmarks(northShoreCourseMap, [
    ['fruit stall scale', 80, 'fruitScale'],
    ['Anahulu paddle stroke', 1330, 'paddleReach'],
    ['Waimea white water', 2860, 'foamFront'],
  ]),
);

test(
  'North Shore pauses the barrel ride, palm fronds and wind farm',
  movingLandmarks(northShoreCourseMap, [
    ['Pipeline surfer in the barrel', 4490, 'boardRoll'],
    ['Sunset palm fronds', 6560, 'frondBend'],
    ['Kahuku wind turbine', 8490, 'bladeTurn'],
  ]),
);

test('North Shore holds the shore and town still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(northShoreCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'fruitScale'],
    [1330, 'paddleReach'],
    [2860, 'foamFront'],
    [4490, 'boardRoll'],
    [6560, 'frondBend'],
    [8490, 'bladeTurn'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(part);
    await expect.poll(pose).not.toBeNull();
    const held = await pose();
    await page.evaluate(
      () =>
        new Promise<void>((done) => {
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => done())),
          );
        }),
    );
    expect(await pose(), part).toBe(held);
  }
});
