import { writeFile } from 'node:fs/promises';
import { effortCourses } from '../fixtures/race-effort';
import {
  ECHELON_NOTIFY,
  resistanceFrame,
  targetResistanceWrite,
  workoutFrame,
} from '../fixtures/echelon';
import { WorldMusic } from '../fixtures/world-music';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

for (const [issue, map, busySecond, folder, offset] of effortCourses) {
  test(
    map.name + ' at the start, busiest stretch and change of pace',
    async ({ api, bluetooth, page, worldRide }) => {
      const music = await WorldMusic.install(page);
      await worldRide.pin('low', 'webgl2');
      const race = await startRace(page, bluetooth, api, map.id, 'mode=solo', {
        catalogue: [map],
        world: true,
      });
      await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
      const cdp = await page.context().newCDPSession(page);
      const version = process.env['EFFORT_CAPTURE'] ?? 'after';
      const capture = async (name: string) => {
        await page.clock.runFor(80);
        if (version === 'check') return;
        await race.board.evaluate(async (board) => {
          await Promise.all(board.getAnimations({ subtree: true }).map((a) => a.finished));
        });
        const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91 });
        await writeFile(
          '../docs/screenshots/' + folder + '/' + issue + '-' + version + '-' + name + '.jpg',
          Buffer.from(frame.data, 'base64'),
        );
      };
      try {
        await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(map.plan.segments[0]!.level));
        const stops = {
          yosemite: [140, 2900, 4820, 6910, 12740],
          winterlude: [140, 2260, 2292, 6320, 7740, 11270, 11340],
          victoria: [90, 140, 1720, 3380, 5160, 7180, 9180],
          vienna: [140, 1190, 2020, 2465, 2550, 3035, 3120, 4710],
          westminster: [140, 300, 430, 1220, 4320, 4420, 4620, 6120],
          wicklow: [140, 3060, 8680, 10150, 14870],
          winnats: [140, 4820, 7060, 9860, 12980],
        } as Record<string, number[] | undefined>;
        const landmarks = stops[map.world];
        const usePlan = !!landmarks;
        const warmupRpm = usePlan ? map.plan.segments[0]!.cadenceAim : 80;
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(warmupRpm));
        await capture('opening');
        const work = map.plan.segments[1]!;
        const workRpm = usePlan ? work.cadenceAim : 85;
        // Keep the fake bike live through each whole-second race update.
        for (let second = 1; second <= map.plan.segments[0]!.duration + 1; second++) {
          const working = second > map.plan.segments[0]!.duration;
          await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(working ? workRpm : warmupRpm));
          await page.clock.fastForward(1000);
          if (second === busySecond) {
            if (offset) await worldRide.startAt(offset);
            await capture('busy');
            for (const metres of landmarks ?? []) {
              await worldRide.startAt(metres);
              await capture(String(metres));
            }
            if (offset) await worldRide.startAt(0);
          }
        }
        await page.clock.runFor(100);
        await expect(race.intervalLabel).toHaveText('Work');
        await capture('effort');
        await expect(race.interval).toContainText(
          work.cadenceAim + ' rpm · Target resistance ' + work.level,
        );
        await expect(race.boardTitle).toBeVisible();
        const trackName = map.world === 'ghent' ? 'ghent-six-day' : map.world;
        const track = async () =>
          (await music.tracks()).find((t) => t.src === 'music/' + trackName + '.ogg');
        if (map.world === 'yosemite') {
          // Only the scene was advanced to the falls. The rider is still on Northside Drive.
          expect(await music.played()).not.toContain('music/yosemite-falls.ogg');
        } else if (map.world === 'bluemountains') {
          // The first interval is beyond Roots Yard. The sound system plays only in earshot.
          await expect.poll(() => music.played()).toContain('music/bluemountains.ogg');
          await expect.poll(track).toMatchObject({ paused: true });
        } else {
          await expect.poll(track).toMatchObject({ paused: false, volume: 0.5 });
        }
        await race.raise.tap();
        await page.clock.runFor(100);
        await expect
          .poll(() => bluetooth.writes().map((w) => w.hex))
          .toContain(targetResistanceWrite(work.level + 1));
        await race.lower.press('Enter');
        await page.clock.runFor(100);
        await expect(race.interval).toContainText('Target resistance ' + work.level);
        await race.pause.tap();
        await page.clock.runFor(100);
        if (map.world !== 'yosemite') await expect.poll(track).toMatchObject({ paused: true });
      } finally {
        await cdp.detach();
      }
    },
  );
}
