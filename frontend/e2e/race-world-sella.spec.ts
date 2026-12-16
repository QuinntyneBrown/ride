// L2-2204. Each moving landmark follows the ride clock while it is in view.
import { sellaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sellaCourseMap, [
    ['hairpin motorbike', 2460, 'motoLean'],
    ['meadow cow', 4920, 'grazingPitch'],
    ['Sassolungo cyclist', 7290, 'pelotonCrank'],
  ]),
);

test(
  'touring wheels and cowbells move and pause on the lower climb',
  movingLandmarks(sellaCourseMap, [
    ['touring wheel', 2460, 'frontWheelAngle'],
    ['grazing bell', 4920, 'cowBellPitch'],
  ]),
);

test(
  'lift cabins and the hotel flag move and pause above the trees',
  movingLandmarks(sellaCourseMap, [
    ['Forcella lift', 9740, 'cabinHeight'],
    ['Maria Flora flag', 11580, 'summitFlagAngle'],
  ]),
);

test('the chase returns smoothly to the road at the first clearing', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await enterCourse(sellaCourseMap, 114, { page, api, bluetooth, worldRide });
  let previous: number | null = null;
  for (let metres = 114; metres <= 116; metres += 0.25) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 2);
    const distance = await worldRide.coursePose('chaseDistance');
    expect(distance).not.toBeNull();
    if (previous !== null) {
      expect(
        Math.abs(distance! - previous),
        'chase distance change at ' + metres + ' m',
      ).toBeLessThan(0.2);
    }
    previous = distance;
  }
});
