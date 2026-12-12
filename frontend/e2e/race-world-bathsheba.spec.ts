// L2-064. A white breaker crosses the reef and holds still on pause.
import { newRiderProgress } from './fixtures/api';
import { bathshebaCourseMap } from './fixtures/course';
import { startRace, stepUntil } from './fixtures/race';
import { WorldMusic } from './fixtures/world-music';
import { echelonBike, ECHELON_NOTIFY, workoutFrame, resistanceFrame } from './fixtures/echelon';
import { expect, test } from './fixtures/test';
import { MapSelectPage } from './pages/map-select.page';
import { RaceSetupPage } from './pages/race-setup.page';
import { RacePage } from './pages/race.page';

test('the Soup Bowl crest rolls over the reef and holds on pause', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const music = await WorldMusic.install(page);
  api.answer('GET', '/api/maps', [bathshebaCourseMap]);
  api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [bathshebaCourseMap.id] });
  await worldRide.pin('low', 'webgl2');
  await bluetooth.remember(echelonBike);
  const race = new RacePage(page);
  const maps = new MapSelectPage(page);
  await maps.open();
  await worldRide.startAt(1225);
  const row = maps.row(bathshebaCourseMap.name);
  await row.root.click();
  const setup = new RaceSetupPage(page);
  await setup.mode('Your best time').click();
  await setup.start.click();
  await expect(race.backend).toBeVisible();
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const metres = await worldRide.reefCrest();
      if (metres !== null) samples.push(metres);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.09);
  const wash = await worldRide.coralWashRadius();
  expect(wash).toBeGreaterThan(4);
  await expect.poll(() => worldRide.coralWashRadius()).not.toBe(wash);
  const track = async () => (await music.tracks()).find((t) => t.src === 'music/bathsheba.ogg');
  await expect.poll(track).toMatchObject({ paused: false });
  await race.pause.click();
  await expect.poll(track).toMatchObject({ paused: true });
  await expect(race.resume).toBeVisible();
  const heldWash = await worldRide.coralWashRadius();
  const held = await worldRide.reefCrest();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await worldRide.reefCrest()).toBe(held);
  expect(await worldRide.coralWashRadius()).toBe(heldWash);
  await race.resume.click();
  await expect.poll(track).toMatchObject({ paused: false });
  await expect.poll(() => worldRide.reefCrest()).not.toBe(held);
});

test.describe('East Coast Road tablet', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('the climb leaves standings and resistance controls usable', async ({
    page,
    api,
    bluetooth,
  }) => {
    const race = await startRace(page, bluetooth, api, bathshebaCourseMap.id, 'mode=solo', {
      catalogue: [bathshebaCourseMap],
    });
    await expect(race.interval).toContainText('80 rpm · Target resistance 14');
    await page.clock.fastForward('06:58');
    await page.clock.runFor(100);
    await page.clock.fastForward(3000);
    await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(11));
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('90 rpm · Target resistance 14');
    await race.boardTitle.tap({ position: { x: 22, y: 10 }, timeout: 2000 });
    await expect(race.callout).toContainText('Mute');
    await race.raise.press('Enter');
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('Target resistance 15');
    await expect(race.resistance).toHaveAccessibleName('Resistance 11 of 32');
    await race.lower.tap();
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('Target resistance 14');
    await race.pause.tap();
    await page.clock.runFor(100);
    await expect(race.resume).toBeVisible();
  });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion holds the stroke and surf above the route'
        : 'pedals track 80 and 90 rpm through the Soup Bowl bend',
      async ({ page, bluetooth, api, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        await worldRide.pin('low', 'webgl2');
        await page.addInitScript(() =>
          Object.assign((window as unknown as { __wzWorldRide: object }).__wzWorldRide, {
            from: 1225,
            measureAnkle: true,
          }),
        );
        const race = await startRace(page, bluetooth, api, bathshebaCourseMap.id, 'mode=solo', {
          catalogue: [bathshebaCourseMap],
          world: true,
        });
        await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
        await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(14));
        const route = await race.routePanel.boundingBox();
        const tau = 2 * Math.PI;
        for (const rpm of [80, 90, 0]) {
          await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
          await page.clock.runFor(128);
          const crest = await worldRide.reefCrest();
          let before = await worldRide.courseBike();
          const start = before.metres;
          for (let i = 0; i < 8; i++) {
            await page.clock.runFor(96);
            const bike = await worldRide.courseBike();
            const a = bike.crankRadians;
            const turn = (a - before.crankRadians + tau) % tau;
            expect(turn / tau).toBeCloseTo(reduced ? 0 : (rpm * 0.096) / 60, 2);
            const pitch = -0.22 - 0.2 * Math.cos(a - 0.5);
            const ankle =
              0.09 - 0.1725 * Math.sin(a) + 0.085 * Math.sin(pitch) + 0.115 * Math.cos(pitch);
            expect(Math.abs(bike.ankleZ - ankle)).toBeLessThan(0.004);
            const slip =
              bike.wheelRadians - before.wheelRadians - (bike.metres - before.metres) / 0.34;
            expect(Math.atan2(Math.sin(slip), Math.cos(slip))).toBeCloseTo(0, 4);
            expect(Math.abs(bike.lean)).toBeLessThan(0.35);
            expect(bike.rearTyreY * 768).toBeLessThan(route!.y - 12);
            before = bike;
          }
          if (rpm) expect(before.metres).toBeGreaterThan(start);
          if (reduced) expect(await worldRide.reefCrest()).toBe(crest);
        }
      },
    );
  }
});

test('the headland shifts on the bend while village shade stays anchored until the rider passes', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, bathshebaCourseMap.id, 'mode=solo', {
    catalogue: [bathshebaCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  async function view(at: number) {
    await worldRide.startAt(at);
    await page.clock.runFor(96);
    return worldRide.coastView();
  }
  const opening = await view(82);
  expect(await worldRide.drawnCourseSections('Foliage')).toBeGreaterThan(0);
  expect(opening.shadeCentre).toBeGreaterThan(82);
  expect((await view(84)).shadeCentre).toBe(opening.shadeCentre);
  expect((await view(175)).shadeCentre).toBeGreaterThan(opening.shadeCentre);
  const bend = await view(1180);
  expect(await worldRide.drawnCourseSections('Foliage')).toBeGreaterThan(0);
  expect(Math.abs(bend.headlandX - opening.headlandX)).toBeGreaterThan(0.15);
});
