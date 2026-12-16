// L2-065. The camels and horse cart at Panorama Point follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { newRiderProgress } from './fixtures/api';
import { gizaCourseMap } from './fixtures/course';
import { echelonBike } from './fixtures/echelon';
import { expect, test } from './fixtures/test';
import { MapSelectPage } from './pages/map-select.page';
import { RaceSetupPage } from './pages/race-setup.page';
import { RacePage } from './pages/race.page';

for (const [actor, metres, part] of [
  ['saddled dromedary', 6820, 'camelHead'],
  ['horse cart', 6800, 'cartPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(gizaCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.gizaMotion(part)).not.toBeNull();
    const first = await worldRide.gizaMotion(part);
    await expect.poll(() => worldRide.gizaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    // The pause dialog and the dynamically mounted scene render on separate frames.
    // Sample after the browser presents the frame already submitted when Pause was clicked.
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
    );
    const held = await worldRide.gizaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.gizaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.gizaMotion(part)).not.toBe(held);
  });
}

for (const [landmark, metres, part] of [
  ['Khafre', 80, 'khafreScreenX'],
  ['Khufu', 1430, 'khufuScreenX'],
  ['Sphinx', 4560, 'sphinxScreenX'],
] as const) {
  test(`the ${landmark} approach frames the monument between the HUD panels`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    api.answer('GET', '/api/maps', [gizaCourseMap]);
    api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [gizaCourseMap.id] });
    await worldRide.pin('low', 'webgl2');
    await bluetooth.remember(echelonBike);
    const maps = new MapSelectPage(page);
    await maps.open();
    await worldRide.startAt(metres);
    await maps.row(gizaCourseMap.name).root.click();
    const setup = new RaceSetupPage(page);
    await setup.mode('Your best time').click();
    await setup.start.click();
    const race = new RacePage(page);
    await worldRide.waitForCourse();
    await expect(race.backend).toBeVisible();
    await expect
      .poll(async () => Math.abs((await worldRide.gizaMotion(part)) ?? Infinity))
      .toBeLessThan(0.56);
  });
}

test(
  'pigeons lift at Khafre and a visitor takes a picture at Khufu',
  movingLandmarks(gizaCourseMap, [
    ['wing above the stone kerb', 80, 'pigeonWing'],
    ['camera above the barriers', 1430, 'cameraPitch'],
  ]),
);

test(
  'the guide points to the pyramids and the shuttle lets people out',
  movingLandmarks(gizaCourseMap, [
    ['guide on the temple walkway', 2950, 'guideArm'],
    ['shuttle by the Sphinx', 4560, 'busDoor'],
  ]),
);

test(
  'a handler waves at Panorama Point and a flag lifts on the return',
  movingLandmarks(gizaCourseMap, [
    ['handler beside a dromedary', 6820, 'handlerWave'],
    ['flag above the post', 9120, 'flagFold'],
  ]),
);

test('the six new movements hold steady in reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(gizaCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'pigeonWing'],
    [1430, 'cameraPitch'],
    [2950, 'guideArm'],
    [4560, 'busDoor'],
    [6820, 'handlerWave'],
    [9120, 'flagFold'],
  ] as const;
  const approach = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of views) {
    await approach(metres);
    const current = await worldRide.coursePose(part);
    expect(current, part).not.toBeNull();
    await approach(metres + 4);
    expect(await worldRide.coursePose(part), part).toBe(current);
  }
  await approach(5540);
  for (const [, part] of views) expect(await worldRide.coursePose(part), part).toBeNull();
  for (const part of ['camelHead', 'cartPosition'] as const) {
    await approach(6820);
    const current = await worldRide.gizaMotion(part);
    expect(current, part).not.toBeNull();
    await approach(6828);
    expect(await worldRide.gizaMotion(part), part).toBe(current);
  }
});

test.describe('Giza Plateau chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view turns toward the three monuments',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(gizaCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [
          80, 136, 1430, 1476, 2568, 2812, 2932, 2940, 2950, 2990, 4052, 4560, 4605, 6468, 6820,
          6860, 9120, 9170,
        ]) {
          await worldRide.startAt(at);
          await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 0);
          expect
            .soft((await worldRide.courseBike()).rearTyreY * 768, String(at))
            .toBeLessThan(panel!.y - 12);
          expect
            .soft(await worldRide.coursePose('leftShoulderX'), String(at))
            .toBeGreaterThan(1 / 3);
          expect.soft(await worldRide.coursePose('rightShoulderX'), String(at)).toBeLessThan(2 / 3);
          if (reduced)
            expect
              .soft(await worldRide.coursePose('chaseDistance'), String(at))
              .toBeCloseTo(reference!, 1);
        }
      },
    );
  }
});

test.describe('Plateau Road skyline and turn', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('the summit and crown clear the race bar at all three viewpoints', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    const race = await enterCourse(gizaCourseMap, 80, { api, page, bluetooth, worldRide });
    const bar = await race.bar.boundingBox();
    expect(bar).not.toBeNull();
    for (const [at, peak] of [
      [80, 'khafrePeak'],
      [1430, 'khufuPeak'],
      [4560, 'sphinxPeak'],
    ] as const) {
      await worldRide.startAt(at);
      await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 0);
      const y = await worldRide.coursePose(peak);
      expect(y, peak).not.toBeNull();
      expect.soft(y! * 768, peak).toBeGreaterThan(bar!.y + bar!.height + 8);
      expect.soft(y! * 768, peak).toBeLessThan(300);
    }
  });
  test('the outside wheel runs farther around the turnout, without skidding', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    const race = await enterCourse(gizaCourseMap, 6820, { api, page, bluetooth, worldRide });
    await expect.poll(() => worldRide.coursePose('turnRadians')).toBeGreaterThan(0.05);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const angle = await worldRide.coursePose('turnRadians');
    const inside = await worldRide.coursePose('innerRoll');
    const outside = await worldRide.coursePose('outerRoll');
    expect(inside).not.toBeNull();
    expect(outside).not.toBeNull();
    expect(outside!).toBeGreaterThan(inside!);
    // Wheel travel in metres equals the arc length of its own rut.
    expect(inside! * 0.52528).toBeCloseTo(angle! * 7.77, 3);
    expect(outside! * 0.52528).toBeCloseTo(angle! * 9.03, 3);
  });
});
