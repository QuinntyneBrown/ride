// L2-064. The mas band moves relative to the fixed spectator barricades on the ride clock.
import { startRace, stepUntil } from './fixtures/race';
import { newRiderProgress } from './fixtures/api';
import { caribanaCourseMap } from './fixtures/course';
import {
  ECHELON_NOTIFY,
  workoutFrame,
  resistanceFrame,
  targetResistanceWrite,
  echelonBike,
} from './fixtures/echelon';
import { expect, test } from './fixtures/test';
import { MapSelectPage } from './pages/map-select.page';
import { RaceSetupPage } from './pages/race-setup.page';
import { WorldMusic } from './fixtures/world-music';
import { RacePage } from './pages/race.page';

test('the mas band and Caribana music move together and hold on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  // Software WebGL compilation plus pause/resume frame steps can exceed 30 s on Windows/CI.
  test.setTimeout(60_000);
  const music = await WorldMusic.install(page);
  api.answer('GET', '/api/maps', [caribanaCourseMap]);
  api.answer('GET', '/api/progress', {
    ...newRiderProgress,
    openMapIds: [caribanaCourseMap.id],
  });
  await worldRide.pin('low', 'webgl2');
  await bluetooth.remember(echelonBike);
  const race = new RacePage(page);
  const maps = new MapSelectPage(page);
  await maps.open();
  const row = maps.row(caribanaCourseMap.name);
  await row.root.click();
  const setup = new RaceSetupPage(page);
  await setup.mode('Your best time').click();
  await setup.start.click();
  await expect(race.backend).toBeVisible({ timeout: 90_000 });

  const displacement = async () => (await worldRide.report())?.paradeMetres ?? null;
  const first = await displacement();
  await expect.poll(() => displacement()).not.toBeNull();
  await expect.poll(() => displacement()).not.toBe(first);
  const track = async () => (await music.tracks()).find((t) => t.src === 'music/caribana.ogg');
  await expect.poll(track).toMatchObject({ volume: 0.5, paused: false });
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  await expect.poll(track).toMatchObject({ paused: true });
  const held = await displacement();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await displacement()).toBe(held);
  await race.resume.click();
  await expect.poll(track).toMatchObject({ paused: false });
  await expect.poll(() => displacement()).not.toBe(held);
});

test('Caribana keeps the cadence aim and target resistance distinct from bike readings', async ({
  page,
  bluetooth,
  api,
}) => {
  const race = await startRace(page, bluetooth, api, caribanaCourseMap.id, 'mode=solo', {
    catalogue: [caribanaCourseMap],
  });
  await expect(race.interval).toContainText('80 rpm · Target resistance 13');
  await page.clock.fastForward('02:01');
  await page.clock.runFor(100);
  await expect(race.interval).toContainText('85 rpm · Target resistance 18');
  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(16));
  await page.clock.runFor(100);
  await expect(race.raise).toBeEnabled();
  await race.raise.press('Enter');
  await expect
    .poll(() => bluetooth.writes().map((w) => w.hex))
    .toContain(targetResistanceWrite(19));
  await page.clock.runFor(100);
  await expect(race.resistance).toHaveAccessibleName('Resistance 16 of 32');
  await expect(race.interval).toContainText('85 rpm · Target resistance 19');
});

test('Ride One matches bike cadence through changes of pace', async ({
  page,
  bluetooth,
  api,
  worldRide,
}) => {
  // Three cadence windows stepped under software WebGL can exceed the 30 s default timeout.
  test.setTimeout(60_000);
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, caribanaCourseMap.id, 'mode=solo', {
    catalogue: [caribanaCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
  const angle = async () => (await worldRide.report())!.crankRadians!;
  for (const rpm of [80, 113, 0]) {
    await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
    await page.clock.runFor(128);
    const start = await angle();
    await page.clock.runFor(240);
    const turn = ((await angle()) - start + 2 * Math.PI) % (2 * Math.PI);
    expect(turn / (2 * Math.PI)).toBeCloseTo((rpm * 0.24) / 60, 1);
  }
});

test.describe('Caribana tablet', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('touching the standings title during a climb does not mute the announcer', async ({
    page,
    bluetooth,
    api,
  }) => {
    const race = await startRace(page, bluetooth, api, caribanaCourseMap.id, 'mode=solo', {
      catalogue: [caribanaCourseMap],
    });
    await page.clock.fastForward('02:01');
    await page.clock.runFor(100);
    await expect(race.callout).toContainText('Target resistance up to 18');
    // Touch the first word, beside the announcer controls.
    await race.boardTitle.tap({ position: { x: 22, y: 10 }, timeout: 2000 });
    await expect(race.callout).toContainText('Mute');
  });
  test('the rear tyre clears the route and reduced motion holds the pedals and parade', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await worldRide.pin('low', 'webgl2');
    const race = await startRace(page, bluetooth, api, caribanaCourseMap.id, 'mode=solo', {
      catalogue: [caribanaCourseMap],
      world: true,
    });
    await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
    await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
    await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
    const route = await race.routePanel.boundingBox();
    const initial = (await worldRide.report())!.laneMarkMetres;
    expect(initial).toBeDefined();
    for (let i = 0; i < 10; i++) {
      await page.clock.fastForward(250);
      const report = await worldRide.report();
      expect(report!.rearTyreY! * 768).toBeLessThan(route!.y - 12);
      expect(report!.crankRadians).toBe(0);
      expect(report!.paradeMetres).toBe(0);
    }
    // The paired lane paint moves back past the bike even with decorative motion off.
    expect((await worldRide.report())!.laneMarkMetres!).toBeLessThan(initial!);
    await race.pause.tap();
    await page.clock.runFor(100);
    await expect(race.resume).toBeVisible();
  });
});

test('Caribana loads pilot rider textures on demand and keeps cadence legible over the course', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  api.answer('GET', '/api/maps', [caribanaCourseMap]);
  api.answer('GET', '/api/progress', {
    ...newRiderProgress,
    openMapIds: [caribanaCourseMap.id],
  });
  await worldRide.pin('low', 'webgl2');
  await bluetooth.remember(echelonBike);

  const loadedUrls: string[] = [];
  page.on('response', (res) => {
    if (res.ok()) loadedUrls.push(res.url());
  });

  const maps = new MapSelectPage(page);
  await maps.open();
  const row = maps.row(caribanaCourseMap.name);
  await expect(row.thumbnail).toHaveAttribute('src', /caribana-parade\.jpg$/);
  await expect.poll(() => row.thumbnailDrawn()).toBe(true);
  // Pilot world and rider assets must stay unloaded while browsing Map Select.
  expect(loadedUrls.some((u) => u.endsWith('/jersey-weave.webp'))).toBe(false);
  expect(loadedUrls.some((u) => u.endsWith('/caribana-tablet.glb'))).toBe(false);

  await row.root.click();
  const setup = new RaceSetupPage(page);
  await setup.mode('Your best time').click();
  await setup.start.click();

  const race = new RacePage(page);
  await expect(race.backend).toBeVisible({ timeout: 90_000 });
  expect(loadedUrls.some((u) => u.endsWith('/caribana-tablet.glb'))).toBe(true);
  expect(loadedUrls.some((u) => u.endsWith('/jersey-weave.webp'))).toBe(true);
  expect(loadedUrls.some((u) => u.endsWith('/bike-carbon.webp'))).toBe(true);

  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(13));
  await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
  await expect(race.cadence).toContainText('90');
  await expect(race.interval).toContainText('80 rpm');
});

test('a loaded Caribana Parade ride continues offline when connectivity drops', async ({
  api,
  bluetooth,
  context,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, caribanaCourseMap.id, 'mode=solo', {
    catalogue: [caribanaCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));

  // Drop connectivity after the course and rider assets are loaded.
  await context.setOffline(true);
  try {
    const beforeKm = parseFloat((await race.distance.textContent())!);
    for (let i = 0; i < 6; i++) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(92));
      await page.clock.fastForward(500);
    }
    const afterKm = parseFloat((await race.distance.textContent())!);
    expect(afterKm).toBeGreaterThan(beforeKm);
    const report = await worldRide.report();
    expect(report?.drawCalls).toBeGreaterThan(0);
    await expect(race.cadence).toContainText('92');
    await expect(race.interval).toContainText('80 rpm');
  } finally {
    await context.setOffline(false);
  }
});
