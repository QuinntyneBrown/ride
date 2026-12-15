// L2-2170. Each moving landmark follows the ride clock while it is in view.
import { mountWashingtonCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(mountWashingtonCourseMap, [
    ['Cog Railway locomotive', 8490, 'trainTravel'],
    ['summit cloud bank', 10320, 'cloudTravel'],
    ['summit spectator cowbell', 12310, 'bellSwing'],
  ]),
);

test(
  'the race pennants and the radiator spring move on ride time',
  movingLandmarks(mountWashingtonCourseMap, [
    ['toll cottage pennants', 80, 'pennantLift'],
    ['water at the radiator stop', 3620, 'dropHeight'],
  ]),
);

test(
  'the raven and weather sensor move and hold on pause',
  movingLandmarks(mountWashingtonCourseMap, [
    ['raven above the Great Gulf', 6370, 'ravenBank'],
    ['weather vane propeller', 10320, 'propellerTurn'],
  ]),
);

test(
  'the wheels turn as the tender climbs its trestle',
  movingLandmarks(mountWashingtonCourseMap, [['tender wheels', 8490, 'tenderTurn']]),
);

test('the mountain stays still in reduced motion as the rider climbs', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(mountWashingtonCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'pennantLift'],
    [3620, 'dropHeight'],
    [6370, 'ravenBank'],
    [8490, 'tenderTurn'],
    [8490, 'trainTravel'],
    [10320, 'propellerTurn'],
    [10320, 'cloudTravel'],
    [12310, 'bellSwing'],
  ] as const;
  const climb = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of views) {
    await climb(metres);
    const first = await worldRide.coursePose(part);
    expect(first, part).not.toBeNull();
    await climb(metres + 6);
    expect(await worldRide.coursePose(part), part).toBe(first);
  }
  await climb(2081);
  for (const [, part] of views) expect(await worldRide.coursePose(part), part).toBeNull();
});

test('the rider keeps right between the centre and edge lines', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await enterCourse(mountWashingtonCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const metres of [80, 3620, 6370, 8490, 10320, 12310]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const offset = await worldRide.coursePose('riderOffset');
    expect(offset, 'handlebars to the right of centre at ' + metres).toBeGreaterThan(0.6);
    expect(offset, 'handlebars clear of the verge at ' + metres).toBeLessThan(3);
  }
});

test('the view follows the rider smoothly out of the cloud', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await enterCourse(mountWashingtonCourseMap, 10364, { page, api, bluetooth, worldRide });
  let previous = await worldRide.coursePose('chaseDistance');
  expect(previous).not.toBeNull();
  for (let at = 10364.25; at <= 10366; at += 0.25) {
    await worldRide.startAt(at);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 2);
    const next = await worldRide.coursePose('chaseDistance');
    expect(next).not.toBeNull();
    expect(Math.abs(next! - previous!), 'following distance over 25 cm at ' + at).toBeLessThan(0.1);
    previous = next;
  }
});
