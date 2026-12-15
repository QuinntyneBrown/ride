// L2-2174. Each moving landmark follows the ride clock while it is in view.
import { napaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(napaCourseMap, [
    ['wine country convertible', 6180, 'carTravel'],
    ['roadside mustard', 1460, 'flowerSway'],
    ['shoulder cyclist', 7840, 'cyclistPedal'],
  ]),
);

test(
  'the hawk and the gate windmill move and hold on pause',
  movingLandmarks(napaCourseMap, [
    ['red-tailed hawk', 1460, 'hawkBank'],
    ['wind pump', 4630, 'sailAngle'],
  ]),
);

test(
  'the valley balloon and mission bell follow the ride clock',
  movingLandmarks(napaCourseMap, [
    ['striped balloon', 6180, 'basketHeight'],
    ['mission bell', 7840, 'bellSwing'],
  ]),
);

test('reduced motion holds the vineyard landmarks as the rider advances', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(napaCourseMap, 1460, { api, bluetooth, page, worldRide });
  const stops = [
    [1460, 'hawkBank'],
    [1460, 'flowerSway'],
    [4630, 'sailAngle'],
    [6180, 'basketHeight'],
    [7840, 'bellSwing'],
    [7840, 'cyclistPedal'],
  ] as const;
  const move = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of stops) {
    await move(metres);
    const first = await worldRide.coursePose(part);
    expect(first, part).not.toBeNull();
    await move(metres + 6);
    expect(await worldRide.coursePose(part), part).toBe(first);
  }
  await move(2081);
  for (const [, part] of stops) expect(await worldRide.coursePose(part), part).toBeNull();
});

test('the bicycle stays inside the right bike lane at all six views', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(napaCourseMap, 80, { api, bluetooth, page, worldRide });
  for (const metres of [80, 1460, 3120, 4630, 6180, 7840]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const offset = await worldRide.coursePose('riderOffset');
    // Allow half a metre on each side for the handlebars.
    expect(offset, 'inside the white stripe at ' + metres).toBeGreaterThan(4.12);
    expect(offset, 'inside the asphalt edge at ' + metres).toBeLessThan(5.15);
  }
});

test('the chase view eases past the first vineyard entrance', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(napaCourseMap, 134, { api, bluetooth, page, worldRide });
  let previous = await worldRide.coursePose('chaseDistance');
  expect(previous).not.toBeNull();
  for (let m = 134.25; m <= 136; m += 0.25) {
    await worldRide.startAt(m);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(m, 2);
    const next = await worldRide.coursePose('chaseDistance');
    expect(next).not.toBeNull();
    expect(Math.abs(next! - previous!), 'chase distance change at ' + m).toBeLessThan(0.1);
    previous = next;
  }
});
