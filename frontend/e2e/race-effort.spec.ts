// L2-064, L2-166. Stage targets stay separate from the bike's readings.
import {
  adelaideCourseMap,
  aguascalientesCourseMap,
  alpeCourseMap,
  austinCourseMap,
  aubisqueCourseMap,
  bayOfIslandsCourseMap,
  blackpoolCourseMap,
  blueMountainsCourseMap,
  bundCourseMap,
  calobraCourseMap,
  cherryBlossomCourseMap,
  diwaliCourseMap,
  etnaCourseMap,
  fishhillCourseMap,
  ghentCourseMap,
  glastonburyCourseMap,
  hanRiverCourseMap,
  ibizaCourseMap,
  itenCourseMap,
  konaCourseMap,
  koppenbergCourseMap,
  kwaremontCourseMap,
  mardigrasCourseMap,
  marrakechCourseMap,
  maunakeaCourseMap,
  machupicchuCourseMap,
  lakeLouiseCourseMap,
  junkanooCourseMap,
  hooverCourseMap,
  grandcanyonCourseMap,
  gizaCourseMap,
  miamiCourseMap,
  mountWashingtonCourseMap,
  monacoCourseMap,
  napaCourseMap,
  okinawaCourseMap,
  overseasCourseMap,
  penllechCourseMap,
  provenceCourseMap,
  romeCourseMap,
  saguaroCourseMap,
  sellaCourseMap,
  southbeachCourseMap,
} from './fixtures/course';
import { cliffsideCoast, effortCourses } from './fixtures/race-effort';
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

for (const [map, aims] of [
  [adelaideCourseMap, [80, 100]],
  [aguascalientesCourseMap, [80, 100]],
  [alpeCourseMap, [60, 75, 80, 90, 100]],
  [austinCourseMap, [78, 100, 120]],
  [aubisqueCourseMap, [70, 80]],
  [bayOfIslandsCourseMap, [85, 110]],
  [blackpoolCourseMap, [75, 95]],
  [blueMountainsCourseMap, [62, 87, 108]],
  [bundCourseMap, [80, 105]],
  [calobraCourseMap, [72, 110]],
  [cherryBlossomCourseMap, [63, 78, 85, 110]],
  [cliffsideCoast, [70, 72, 98]],
  [diwaliCourseMap, [65, 100]],
  [etnaCourseMap, [80, 93]],
  [fishhillCourseMap, [50, 100]],
  [ghentCourseMap, [80, 120]],
  [glastonburyCourseMap, [65, 104]],
  [hanRiverCourseMap, [80, 110]],
  [ibizaCourseMap, [65, 110]],
  [itenCourseMap, [80, 110]],
  [konaCourseMap, [72, 110]],
  [koppenbergCourseMap, [62, 90]],
  [kwaremontCourseMap, [60, 90]],
  [mardigrasCourseMap, [60, 110]],
  [marrakechCourseMap, [64, 110]],
  [maunakeaCourseMap, [80, 85, 90, 100]],
  [machupicchuCourseMap, [80, 85, 90, 100]],
  [lakeLouiseCourseMap, [80, 110]],
  [junkanooCourseMap, [80, 82, 85, 89, 100, 105]],
  [hooverCourseMap, [80, 85, 90, 100]],
  [grandcanyonCourseMap, [70, 75, 80, 90, 110]],
  [gizaCourseMap, [80, 85, 90]],
  [miamiCourseMap, [60, 110]],
  [mountWashingtonCourseMap, [80, 85, 90]],
  [monacoCourseMap, [80, 88, 100]],
  [napaCourseMap, [60, 100]],
  [okinawaCourseMap, [80, 110]],
  [overseasCourseMap, [60, 120]],
  [penllechCourseMap, [60, 80]],
  [provenceCourseMap, [82, 95]],
  [romeCourseMap, [80, 120]],
  [saguaroCourseMap, [80, 105]],
  [sellaCourseMap, [85, 90]],
  [southbeachCourseMap, [85, 95]],
] as const) {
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
      for (const rpm of aims) {
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
        await page.clock.runFor(64);
        // A quarter turn either side of the forward extremum has the same Z.
        // Check the full stroke regardless of the crank angle at a pace change.
        const stroke: number[] = [];
        const period = 60000 / rpm;
        let elapsed = 0;
        for (let quarter = 0; quarter <= 4; quarter++) {
          const target = Math.round((period * quarter) / 4);
          if (target > elapsed) await page.clock.runFor(target - elapsed);
          elapsed = target;
          const ankle = await worldRide.riderAnkle();
          expect(ankle).not.toBeNull();
          stroke.push(ankle!);
        }
        // Allow one 16 ms animation frame of travel around the crank.
        expect(Math.abs(stroke[4]! - stroke[0]!), rpm + ' rpm').toBeLessThan(0.035);
        expect(Math.max(...stroke) - Math.min(...stroke), rpm + ' rpm').toBeGreaterThan(0.18);
      }
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(0));
      await page.clock.runFor(64);
      const coast = await worldRide.riderAnkle();
      await page.clock.runFor(240);
      expect(await worldRide.riderAnkle()).toBeCloseTo(coast!, 4);
    },
  );
}

for (const [, map, , , offset, points] of effortCourses) {
  const fixedChase = [
    'independence',
    'isleofman',
    'jaipur',
    'joshuatree',
    'jouvert',
    'junkanoo',
    'kilauea',
    'knicks',
    'kona',
    'koppenberg',
    'kwaremont',
    'kyoto',
    'lakefront',
    'lakelouise',
    'letras',
    'lisbon',
    'loire',
    'machupicchu',
    'mardigras',
    'marinabay',
    'marrakech',
    'maunakea',
    'merce',
    'miami',
    'moab',
    'monaco',
    'montmartre',
    'montreal',
    'montroyal',
    'mountwashington',
    'muertos',
    'mulholland',
    'murdehuy',
    'napa',
    'northshore',
    'nottinghill',
    'nuevedejulio',
    'okinawa',
    'oktoberfest',
    'oldtown',
    'oregon',
    'outback',
    'overseas',
    'paine',
    'palouse',
    'pamplona',
    'penllech',
    'pikeplace',
    'playground',
    'poggio',
    'prague',
    'prairie',
    'prospect',
    'provence',
    'pueblos',
    'quebec',
    'redoute',
    'rome',
    'route66',
    'saguaro',
    'sambadrome',
    'santamonica',
    'seapoint',
    'sella',
    'sellaronda',
    'serpentine',
    'sevensisters',
    'sfhills',
    'shibuya',
    'silverstone',
    'skye',
    'songkran',
    'southbeach',
    'stampede',
    'stanleypark',
    'stbernard',
    'stelvio',
    'steppe',
    'stpatricks',
    'strade',
    'strasbourg',
    'suburbia',
    'surfers',
    'sydneyharbour',
    'tahoe',
    'tamalpais',
    'teide',
    'telaviv',
    'tempelhof',
    'teotihuacan',
    'timessquare',
    'toronto',
    'tourmalet',
    'tremola',
    'trollstigen',
    'tulips',
    'utrecht',
    'valais',
    'valparaiso',
    'vegas',
    'veleta',
    'velodrome',
    'venice',
    'ventoux',
    'verona',
    'vicecity',
    'victoria',
    'vienna',
    'westminster',
    'wicklow',
    'winnats',
    'winterlude',
    'yosemite',
  ].includes(map.world);
  const raisedView =
    fixedChase ||
    ['cherryblossom', 'chicago', 'chichen', 'cypress', 'hardknott', 'havana', 'hoover'].includes(
      map.world,
    );
  for (const motion of raisedView
    ? (['reduce', 'no-preference'] as const)
    : (['reduce'] as const)) {
    test(
      map.name +
        ' keeps the rear tyre clear of the route with ' +
        (motion === 'reduce' ? 'reduced motion' : 'landmark views'),
      async ({ page, api, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: motion });
        const race = await enterCourse(map, 0, { page, api, bluetooth, worldRide });
        const route = await race.routePanel.boundingBox();
        const shoulders = [
          'hardknott',
          'hoover',
          'okinawa',
          'overseas',
          'palouse',
          'sfhills',
          'victoria',
          'vienna',
          'westminster',
          'wicklow',
          'winnats',
          'winterlude',
          'yosemite',
        ].includes(map.world);
        const power = shoulders ? await race.power.boundingBox() : null;
        const board = shoulders ? await race.board.boundingBox() : null;
        const approach = await worldRide.coursePose('chaseDistance');
        for (const metres of new Set([0, offset, ...points, map.distanceKm * 1000 - 5])) {
          await worldRide.startAt(metres);
          await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
          if (
            map.world === 'yosemite' &&
            motion === 'no-preference' &&
            [2900, 4820, 9640, 9652, 12740].includes(metres)
          ) {
            const eye = await worldRide.coursePose('chaseDistance');
            expect(eye).not.toBeNull();
            expect.soft(eye!, 'inside the verge at ' + metres + ' m').toBeLessThanOrEqual(3.5);
          }
          if (map.world === 'kilauea' && motion === 'no-preference' && metres === 5680) {
            const glow = await worldRide.coursePose('craterGlowX');
            expect(glow).not.toBeNull();
            const powerBox = (await race.power.boundingBox())!;
            const boardBox = (await race.board.boundingBox())!;
            expect.soft(glow! * 1024).toBeGreaterThan(powerBox.x + powerBox.width);
            expect.soft(glow! * 1024).toBeLessThan(boardBox.x);
          }
          if (map.world === 'sambadrome' && motion === 'no-preference') {
            const across = await worldRide.coursePose('acrossRunway');
            expect(across).not.toBeNull();
            expect.soft(across!, 'costume clearance at ' + metres + ' m').toBeLessThanOrEqual(4.5);
          }
          if (map.world === 'pueblos' && motion === 'no-preference' && metres === 3420) {
            const keep = await worldRide.coursePose('zaharaRoofY');
            const bar = (await race.bar.boundingBox())!;
            expect(keep).not.toBeNull();
            expect
              .soft(keep! * 768, 'Zahara above the village')
              .toBeGreaterThan(bar.y + bar.height + 12);
          }
          if (
            motion === 'no-preference' &&
            ((map.world === 'serpentine' && metres === 4522) ||
              (map.world === 'skye' && metres >= 6332 && metres <= 6335) ||
              (map.world === 'songkran' && metres === 9304.5) ||
              (map.world === 'stampede' && metres === 4552) ||
              (map.world === 'yosemite' && (metres === 9640 || metres === 9652)))
          ) {
            const x = await worldRide.coursePose('sideLandmarkX');
            expect(x).not.toBeNull();
            const powerBox = (await race.power.boundingBox())!;
            const standings = (await race.board.boundingBox())!;
            expect
              .soft(x! * 1024, 'landmark beside the rider')
              .toBeGreaterThan(powerBox.x + powerBox.width);
            expect.soft(x! * 1024, 'landmark beside the rider').toBeLessThan(standings.x);
            if (map.world === 'skye') {
              expect(await worldRide.coursePose('cascadeArea')).toBeGreaterThanOrEqual(0.015);
            }
            if (map.world === 'yosemite') {
              expect.soft(512 - x! * 1024, 'falls left of the jersey').toBeGreaterThanOrEqual(115);
            }
            if (map.world === 'serpentine' || map.world === 'skye') {
              expect.soft(x! * 1024 - 512, 'clear of the jersey').toBeGreaterThanOrEqual(115);
            }
          }
          if (map.world === 'lisbon') {
            const lateral = await worldRide.coursePose('acrossAlfama');
            expect(lateral).not.toBeNull();
            expect.soft(lateral!, 'balcony clearance at ' + metres + ' m').toBeLessThan(4.9);
          }
          if (shoulders) {
            const left = await worldRide.coursePose('leftShoulderX');
            const right = await worldRide.coursePose('rightShoulderX');
            expect(left).not.toBeNull();
            expect(right).not.toBeNull();
            if (map.world === 'winnats' && Math.abs(metres - 9860) <= 20) {
              expect
                .soft((right! - left!) * 1024, 'jersey width at ' + metres)
                .toBeGreaterThanOrEqual(40);
            }
            expect
              .soft(left! * 1024, 'left shoulder at ' + metres + ' m')
              .toBeGreaterThan(power!.x + power!.width);
            expect.soft(right! * 1024, 'right shoulder at ' + metres + ' m').toBeLessThan(board!.x);
          }
          if (['westminster', 'vienna', 'victoria'].includes(map.world)) {
            expect
              .soft(await worldRide.coursePose('chaseDistance'), 'rider distance at ' + metres)
              .toBeLessThanOrEqual(6);
          }
          const tyre = await worldRide.coursePose('rearTyreY');
          expect(tyre).not.toBeNull();
          if (motion === 'reduce' && fixedChase) {
            expect
              .soft(await worldRide.coursePose('chaseDistance'), 'chase at ' + metres + ' m')
              .toBeCloseTo(approach!, 1);
          }
          expect.soft(tyre! * 768, 'rear tyre at ' + metres + ' m').toBeLessThan(route!.y - 12);
        }
      },
    );
  }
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
