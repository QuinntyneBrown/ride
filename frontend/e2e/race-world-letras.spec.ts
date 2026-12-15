// Issue #2155. Each moving landmark follows the ride clock while it is in view.
import { letrasCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Letras moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(letrasCourseMap, [
    ['Fresno chiva', 3620, 'chivaStation'],
    ['Padua freight lorry', 11840, 'lorryStation'],
    ['Colombian road cyclist', 7680, 'localCyclist'],
    ['Ruta 50 cloud bank', 16920, 'cloudDrift'],
  ]),
);

test(
  'Letras harvest, wheels and mountain hummingbird follow the ride clock and pause',
  movingLandmarks(letrasCourseMap, [
    ['coffee picker’s hand', 80, 'pickingHeight'],
    ['chiva wheel', 3620, 'tyreAngle'],
    ['lorry wheel', 11840, 'tyreAngle'],
    ['buffy helmetcrest', 21490, 'wingAngle'],
  ]),
);

test('Letras traffic climbs beside the bicycle in both towns', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await enterCourse(letrasCourseMap, 3620, { page, api, bluetooth, worldRide });
  for (const [metres, vehicle] of [
    [3620, 'chivaStation'],
    [11840, 'lorryStation'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(vehicle);
    await expect.poll(pose).not.toBeNull();
    const start = await pose();
    await expect.poll(pose).toBeGreaterThan(start!);
    // Keep a clear strip around the centreline rider throughout the passing manoeuvre.
    expect(await worldRide.coursePose('vehicleLane')).toBeGreaterThan(1.95);
    expect(await worldRide.coursePose('vehicleLane')).toBeLessThan(2.55);
    expect(await worldRide.coursePose('nearestCyclistLane')).toBeLessThan(-0.95);
  }
});

test('Letras keeps all six scenes still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(letrasCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'pickingHeight'],
    [3620, 'chivaStation'],
    [3620, 'tyreAngle'],
    [7680, 'localCyclist'],
    [11840, 'lorryStation'],
    [16920, 'cloudDrift'],
    [21490, 'wingAngle'],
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

test.describe('Letras chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('keeps the rear tyre above the tablet route panel through the climb', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(letrasCourseMap, 80, { page, api, bluetooth, worldRide });
    const panel = await race.routePanel.boundingBox();
    expect(panel).not.toBeNull();
    for (const m of [
      80, 118, 125.5, 126, 3620, 3650, 7680, 7700, 7708, 7710, 11840, 11870, 16920, 16990, 21490,
      21518,
    ]) {
      await worldRide.startAt(m);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, 'rear wheel at ' + m + ' m')
        .toBeLessThan(panel!.y - 12);
      expect
        .soft(await worldRide.coursePose('chaseDistance'), 'camera distance at ' + m + ' m')
        .toBeLessThan(8);
    }
  });
});
