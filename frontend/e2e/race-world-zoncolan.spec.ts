import { WorldMusic } from './fixtures/world-music';
// Zoncolan (#2253). Each moving landmark follows the ride clock while it is in view.
import { zoncolanOvaroCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { startRace, stepUntil } from './fixtures/race';
import { ECHELON_NOTIFY, workoutFrame, resistanceFrame } from './fixtures/echelon';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(zoncolanOvaroCourseMap, [
    ['Zoncolan climber', 4910, 'pedalAngle'],
    ['pasture cow', 10910, 'grazingAngle'],
    ['summit tricolour', 12180, 'flagTip'],
  ]),
);

test.describe('Ovaro road tablet', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('the climb leaves standings and resistance controls usable', async ({
    page,
    api,
    bluetooth,
  }) => {
    const race = await startRace(page, bluetooth, api, zoncolanOvaroCourseMap.id, 'mode=solo', {
      catalogue: [zoncolanOvaroCourseMap],
    });
    await expect(race.interval).toContainText('80 rpm · Target resistance 12');
    await page.clock.fastForward('17:58');
    await page.clock.runFor(100);
    await page.clock.fastForward(3000);
    await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(11));
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('100 rpm · Target resistance 21');
    await race.boardTitle.tap({ position: { x: 22, y: 10 }, timeout: 2000 });
    await expect(race.callout).toContainText('Mute');
    await race.raise.press('Enter');
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('Target resistance 22');
    await expect(race.resistance).toHaveAccessibleName('Resistance 11 of 32');
    await race.lower.tap();
    await page.clock.runFor(100);
    await expect(race.interval).toContainText('Target resistance 21');
    await race.pause.tap();
    await page.clock.runFor(100);
    await expect(race.resume).toBeVisible();
  });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion holds the stroke above the route'
        : 'pedals track 80 and 100 rpm on the forest ramp',
      async ({ page, bluetooth, api, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        await worldRide.pin('low', 'webgl2');
        await page.addInitScript(() =>
          Object.assign((window as unknown as { __wzWorldRide: object }).__wzWorldRide, {
            from: 4905,
            measureAnkle: true,
          }),
        );
        const race = await startRace(page, bluetooth, api, zoncolanOvaroCourseMap.id, 'mode=solo', {
          catalogue: [zoncolanOvaroCourseMap],
          world: true,
        });
        await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
        await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(14));
        const route = await race.routePanel.boundingBox();
        for (const metres of [140, 2150, 4910, 9700, 10910, 12180, 4905]) {
          await worldRide.startAt(metres);
          await page.clock.runFor(96);
          const tyre = (await worldRide.courseBike()).rearTyreY * 768;
          expect(tyre, String(metres)).toBeLessThan(route!.y - 12);
          expect(tyre, String(metres)).toBeGreaterThan(route!.y - 130);
        }
        const tau = 2 * Math.PI;
        for (const rpm of [80, 100, 0]) {
          await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
          await page.clock.runFor(128);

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
        }
      },
    );
  }
});

// Given the forest ramp, shade stays on the painted climb as the rider passes it.
test('forest shade follows the climb and the Zoncolan track pauses with the rider', async ({
  page,
  bluetooth,
  api,
  worldRide,
}) => {
  const music = await WorldMusic.install(page);
  const race = await enterCourse(zoncolanOvaroCourseMap, 4910, { page, bluetooth, api, worldRide });
  const track = async () => (await music.tracks()).find((t) => t.src === 'music/zoncolan.ogg');
  await expect.poll(track).toMatchObject({ paused: false });
  expect(await worldRide.drawnCourseSections('CarnicTrees')).toBeGreaterThan(0);
  expect(await worldRide.drawnCourseSections('GiroChalk')).toBeGreaterThan(0);
  const shade = async () => (await worldRide.coastView()).shadeCentre;
  const first = await shade();
  expect(first).toBeGreaterThan(4910);
  await worldRide.startAt(4911);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4911, 0);
  expect(await shade()).toBe(first);
  await worldRide.startAt(4960);
  await expect.poll(shade).toBeGreaterThan(first);
  await race.pause.click();
  await expect.poll(track).toMatchObject({ paused: true });
  await race.resume.press('Enter');
  await expect.poll(track).toMatchObject({ paused: false });
});
