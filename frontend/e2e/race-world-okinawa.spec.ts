// L2-2178. Each moving landmark follows the ride clock while it is in view.
import { okinawaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(okinawaCourseMap, [
    ['village cycad', 2760, 'cycadSway'],
    ['coral beach swimmer', 11830, 'swimmerStroke'],
    ['Manzamo surf', 16190, 'foamTravel'],
  ]),
);

test(
  'the Hentona bus and the shop banner stop on pause',
  movingLandmarks(okinawaCourseMap, [
    ['Route 67 bus', 80, 'busTravel'],
    ['village shop banner', 2760, 'bannerFold'],
  ]),
);

test(
  'the Kouri launch, Manza trike and cape sightseeing boat follow race time',
  movingLandmarks(okinawaCourseMap, [
    ['Kouri covered launch', 5470, 'skiffTravel'],
    ['Manza pedal trike', 11830, 'pedalTurn'],
    ['Manzamo sightseeing boat', 16190, 'glassBoatTravel'],
  ]),
);

test('reduced motion holds the Okinawa vehicles and shop banner still', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(okinawaCourseMap, 80, { api, bluetooth, page, worldRide });
  const actors = [
    [80, 'busTravel'],
    [2760, 'bannerFold'],
    [5470, 'skiffTravel'],
    [11830, 'pedalTurn'],
    [16190, 'glassBoatTravel'],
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

test('the chase view eases past the Hentona stop', async ({ api, bluetooth, page, worldRide }) => {
  await enterCourse(okinawaCourseMap, 114, { api, bluetooth, page, worldRide });
  let previous = await worldRide.coursePose('chaseDistance');
  expect(previous).not.toBeNull();
  for (let m = 114.25; m <= 116; m += 0.25) {
    await worldRide.startAt(m);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(m, 2);
    const next = await worldRide.coursePose('chaseDistance');
    expect(next).not.toBeNull();
    expect(Math.abs(next! - previous!), 'chase distance change at ' + m).toBeLessThan(0.1);
    previous = next;
  }
});
