// L2-2183. Each moving landmark follows the ride clock while it is in view.
import { overseasCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(overseasCourseMap, [
    ['Marathon coconut palm', 80, 'palmSway'],
    ['Moser Channel fishing boat', 4420, 'boatTravel'],
    ['historic-span pelican', 6310, 'pelicanWing'],
  ]),
);

test(
  'the Pigeon Key Express and island flag follow play and pause',
  movingLandmarks(overseasCourseMap, [
    ['Pigeon Key Express', 1510, 'tramTravel'],
    ['Pigeon Key flag', 2870, 'flagFold'],
  ]),
);

test(
  'Fred and the fishing rod move on opposite sides of the missing arch',
  movingLandmarks(overseasCourseMap, [
    ['Fred the Tree', 6310, 'fredSway'],
    ['western pier rod', 7156, 'rodTilt'],
  ]),
);

test(
  'the sunshade on Little Duck Key moves with the breeze',
  movingLandmarks(overseasCourseMap, [['beach sunshade', 8020, 'sunshadeFold']]),
);

test('reduced motion holds the tram and the windblown landmarks still', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(overseasCourseMap, 1510, { api, bluetooth, page, worldRide });
  const actors = [
    [1510, 'tramTravel'],
    [2870, 'flagFold'],
    [6310, 'fredSway'],
    [7156, 'rodTilt'],
    [8020, 'sunshadeFold'],
  ] as const;
  const moveTo = async (m: number) => {
    await worldRide.startAt(m);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(m, 0);
  };
  for (const [metres, part] of actors) {
    await moveTo(metres);
    const frozen = await worldRide.coursePose(part);
    expect(frozen, part).not.toBeNull();
    await moveTo(metres + 5);
    expect(await worldRide.coursePose(part), part).toBe(frozen);
  }
  await moveTo(2081);
  for (const [, part] of actors) expect(await worldRide.coursePose(part), part).toBeNull();
});

test('the chase view eases past the Marathon sign', async ({ api, bluetooth, page, worldRide }) => {
  await enterCourse(overseasCourseMap, 117, { api, bluetooth, page, worldRide });
  let previous = await worldRide.coursePose('chaseDistance');
  expect(previous).not.toBeNull();
  for (let m = 117.25; m <= 119; m += 0.25) {
    await worldRide.startAt(m);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(m, 2);
    const next = await worldRide.coursePose('chaseDistance');
    expect(next).not.toBeNull();
    expect(Math.abs(next! - previous!), 'chase distance change at ' + m).toBeLessThan(0.1);
    previous = next;
  }
});
