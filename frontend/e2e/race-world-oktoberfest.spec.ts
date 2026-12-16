// L2-2179. Each moving landmark follows the ride clock while it is in view.
import { oktoberfestCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Oktoberfest moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(oktoberfestCourseMap, [
    ['brass musician', 1860, 'brassBeat'],
    ['brewery dray', 3410, 'drayTravel'],
    ['Ferris wheel', 10190, 'wheelTurn'],
  ]),
);

test(
  'Oktoberfest pauses the tower, trombone slide and team of horses',
  movingLandmarks(oktoberfestCourseMap, [
    ['revolving stein', 80, 'steinTurn'],
    ['trombone slide', 1860, 'slideReach'],
    ['leading horse', 3410, 'horseStep'],
  ]),
);

test(
  'Oktoberfest pauses the concert balloons, almond roaster and double carousel',
  movingLandmarks(oktoberfestCourseMap, [
    ['concert balloons', 5790, 'balloonRise'],
    ['almond roaster', 7710, 'almondTurn'],
    ['carousel', 10190, 'roundaboutTurn'],
  ]),
);

test('Oktoberfest holds the parade and fairground still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(oktoberfestCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'steinTurn'],
    [1860, 'slideReach'],
    [3410, 'horseStep'],
    [5790, 'balloonRise'],
    [7710, 'almondTurn'],
    [10190, 'roundaboutTurn'],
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
