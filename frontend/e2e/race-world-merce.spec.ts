// L2-2163. Each moving landmark follows the ride clock while it is in view.
import { merceCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'La Mercè moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(merceCourseMap, [
    ['gegant procession', 2240, 'giantTurn'],
    ['correfoc spark shower', 4580, 'sparkPhase'],
    ['Montjuïc fireworks', 12260, 'burstRadius'],
  ]),
);

test(
  'La Mercè holds the flag, capgrossos and dragon on pause',
  movingLandmarks(merceCourseMap, [
    ['senyera on Via Laietana', 80, 'bannerTurn'],
    ['capgròs step', 2240, 'maskStep'],
    ['horned dragon at the correfoc', 4580, 'jawAngle'],
  ]),
);

test(
  'La Mercè holds the aleta, sardana and fountain on pause',
  movingLandmarks(merceCourseMap, [
    ['casteller raising a hand', 6760, 'salute'],
    ['linked hands on Pla de la Seu', 9320, 'handHeight'],
    ['Magic Fountain', 12260, 'jetHeight'],
  ]),
);

test('La Mercè leaves the whole road clear of the procession', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await enterCourse(merceCourseMap, 2240, { page, api, bluetooth, worldRide });
  for (const metres of [2240, 2256, 2270, 4580, 4590, 4600]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const clearance = await worldRide.coursePose('innerEdge');
    // Distance from the road centre to the nearest point of a turning costume.
    expect.soft(clearance, 'costume at ' + metres).toBeGreaterThan(8.1);
  }
});

test('La Mercè keeps all six scenes still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(merceCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'bannerTurn'],
    [2240, 'giantTurn'],
    [2240, 'maskStep'],
    [4580, 'sparkPhase'],
    [4580, 'jawAngle'],
    [6760, 'salute'],
    [9320, 'handHeight'],
    [12260, 'burstRadius'],
    [12260, 'jetHeight'],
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

test.describe('La Mercè chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });

  test('keeps the bicycle clear of the route panel and eases past the giants and sparks', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(merceCourseMap, 80, { api, page, bluetooth, worldRide });
    const panel = await race.routePanel.boundingBox();
    let previousDistance = 0;
    let previousMetres = -10;
    for (const m of [
      80, 2240, 2272, 2273, 2274, 2275, 2276, 4580, 4608, 4609, 4610, 4611, 4612, 6760, 9320, 12260,
    ]) {
      await worldRide.startAt(m);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, String(m))
        .toBeLessThan(panel!.y - 12);
      const distance = await worldRide.coursePose('chaseDistance');
      expect(distance).not.toBeNull();
      if (m === previousMetres + 1)
        expect.soft(Math.abs(distance! - previousDistance), 'chase step at ' + m).toBeLessThan(0.4);
      previousDistance = distance!;
      previousMetres = m;
    }
  });
});
