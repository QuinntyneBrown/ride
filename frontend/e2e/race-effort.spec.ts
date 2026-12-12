// L2-064, L2-166. Stage targets stay separate from the bike's readings.
import {
  adelaideCourseMap,
  aguascalientesCourseMap,
  algarveCourseMap,
  alpeCourseMap,
  amsterdamCourseMap,
  angelsCourseMap,
  angkorCourseMap,
  angliruCourseMap,
  antwerpCourseMap,
  arenbergCourseMap,
} from './fixtures/course';
import {
  ECHELON_NOTIFY,
  resistanceFrame,
  targetResistanceWrite,
  workoutFrame,
} from './fixtures/echelon';
import { enterCourse } from './fixtures/landmarks';
import { hideTab, showTab } from './fixtures/tab';
import { WorldMusic } from './fixtures/world-music';
import { startRace, stepUntil } from './fixtures/race';
import { expect, test } from './fixtures/test';

test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });

for (const [map, warmup, target] of [
  [adelaideCourseMap, '04:31', 14],
  [aguascalientesCourseMap, '04:01', 12],
] as const) {
  test(
    map.name + ' shows stage targets and keeps the standings clear on a climb',
    async ({ page, bluetooth, api }) => {
      const race = await startRace(page, bluetooth, api, map.id, 'mode=solo', { catalogue: [map] });
      await expect(race.interval).toContainText('80 rpm · Target resistance ' + target);
      await page.clock.fastForward(warmup);
      await page.clock.runFor(100);
      await expect(race.interval).toContainText('85 rpm · Target resistance 18');
      await expect(race.callout).toContainText('Target resistance up to 18');
      await race.boardTitle.tap({ position: { x: 22, y: 10 }, timeout: 2000 });
      await expect(race.callout).toContainText('Mute');
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(16));
      await page.clock.runFor(100);
      await race.raise.press('Enter');
      await expect
        .poll(() => bluetooth.writes().map((w) => w.hex))
        .toContain(targetResistanceWrite(19));
      await page.clock.runFor(100);
      await expect(race.resistance).toHaveAccessibleName('Resistance 16 of 32');
      await expect(race.interval).toContainText('85 rpm · Target resistance 19');
    },
  );

  test(
    map.name + ' suspends the course track while paused or hidden and releases it on exit',
    async ({ page, api, bluetooth, worldRide }) => {
      const music = await WorldMusic.install(page);
      const race = await enterCourse(map, 0, { page, api, bluetooth, worldRide });
      const track = async () =>
        (await music.tracks()).find((t) => t.src === 'music/' + map.world + '.ogg');
      await expect.poll(track).toMatchObject({ volume: 0.5, paused: false });
      await race.pause.tap();
      await expect.poll(track).toMatchObject({ paused: true });
      await race.resume.tap();
      await expect.poll(track).toMatchObject({ paused: false });
      await hideTab(page);
      await expect.poll(track).toMatchObject({ paused: true });
      await showTab(page);
      await expect.poll(track).toMatchObject({ paused: false });
      await race.end.click();
      await expect.poll(track).toBeUndefined();
    },
  );
}

for (const map of [adelaideCourseMap, aguascalientesCourseMap, alpeCourseMap]) {
  test(
    map.name + ' matches pedal turns to measured cadence and holds on coasting',
    async ({ page, bluetooth, api, worldRide }) => {
      await worldRide.pin('low', 'webgl2');
      await page.addInitScript(() => {
        Object.assign((window as unknown as { __wzWorldRide: object }).__wzWorldRide, {
          measureAnkle: true,
        });
      });
      const race = await startRace(page, bluetooth, api, map.id, 'mode=solo', {
        catalogue: [map],
        world: true,
      });
      await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      for (const rpm of map === alpeCourseMap ? [60, 75, 80, 90, 100] : [80, 100]) {
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
        await page.clock.runFor(64);
        const start = await worldRide.riderAnkle();
        expect(start).not.toBeNull();
        const period = 60000 / rpm;
        await page.clock.runFor(Math.floor(period / 4));
        const quarter = await worldRide.riderAnkle();
        await page.clock.runFor(Math.ceil((period * 3) / 4));
        // Allow one 16 ms animation frame of travel around the crank.
        expect(Math.abs((await worldRide.riderAnkle())! - start!)).toBeLessThan(0.035);
        expect(Math.abs(quarter! - start!)).toBeGreaterThan(0.05);
      }
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(0));
      await page.clock.runFor(64);
      const coast = await worldRide.riderAnkle();
      await page.clock.runFor(240);
      expect(await worldRide.riderAnkle()).toBeCloseTo(coast!, 4);
    },
  );
}

for (const [map, points] of [
  [adelaideCourseMap, [320, 14115]],
  [aguascalientesCourseMap, [65, 125]],
  [algarveCourseMap, [330, 530]],
  [alpeCourseMap, [4550, 4860]],
  [amsterdamCourseMap, [380, 130]],
  [angelsCourseMap, [1360, 1420]],
  [angkorCourseMap, [480, 575]],
  [angliruCourseMap, [14200, 14890]],
  [antwerpCourseMap, [19900, 20810]],
  [arenbergCourseMap, [1250]],
] as const) {
  test(
    map.name + ' keeps the rear tyre clear of the route with reduced motion',
    async ({ page, api, bluetooth, worldRide }) => {
      await page.emulateMedia({ reducedMotion: 'reduce' });
      const race = await enterCourse(map, 0, { page, api, bluetooth, worldRide });
      const route = await race.routePanel.boundingBox();
      for (const metres of [0, ...points, map.distanceKm * 1000 - 5]) {
        await worldRide.startAt(metres);
        await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
        const tyre = await worldRide.coursePose('rearTyreY');
        expect(tyre).not.toBeNull();
        expect(tyre! * 768, 'rear tyre at ' + metres + ' m').toBeLessThan(route!.y - 12);
      }
    },
  );
}

test('the contact shadow follows the 12 and 42 degree banks of the pursuit oval', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await enterCourse(aguascalientesCourseMap, 0, { page, api, bluetooth, worldRide });
  for (const [metres, bank] of [
    [0, 12],
    [65, 42],
    [125, 12],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    expect(await worldRide.coursePose('shadowTiltDegrees')).toBeCloseTo(bank, 1);
  }
});
