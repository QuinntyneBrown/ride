// L2-2205. Each moving landmark follows the ride clock while it is in view.
import { sellaRondaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test('Corvara keeps the chase camera behind the rider through the starting lights', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await enterCourse(sellaRondaCourseMap, 0, { api, bluetooth, page, worldRide });
  for (const metres of [0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 11650]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const distance = await worldRide.coursePose('chaseDistance');
    expect.soft(distance, 'camera clearance at ' + metres + ' m').toBeGreaterThanOrEqual(4);
  }
});

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sellaRondaCourseMap, [
    ['Corvara cycling bunch', 200, 'bunchCrank'],
    ['Passo Sella motorbike', 7700, 'bankAngle'],
    ['Gardena refuge flag', 10100, 'flagTip'],
  ]),
);
