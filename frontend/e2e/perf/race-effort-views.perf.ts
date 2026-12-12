import { writeFile } from 'node:fs/promises';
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
} from '../fixtures/course';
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

for (const [issue, map, busySecond, folder, offset] of [
  [2455, adelaideCourseMap, 26, 'adelaide', 0],
  [2456, aguascalientesCourseMap, 10, 'aguascalientes', 0],
  [2457, algarveCourseMap, 1, 'algarve', 530],
  [2458, alpeCourseMap, 1, 'alpe', 4860],
  [2459, amsterdamCourseMap, 1, 'amsterdam-canals', 130],
  [2460, angelsCourseMap, 1, 'els-angels', 1420],
  [2461, angkorCourseMap, 1, 'angkor-temples', 575],
  [2462, angliruCourseMap, 1, 'alto-angliru', 14890],
  [2463, antwerpCourseMap, 1, 'antwerp-port-sprint', 20810],
  [2464, arenbergCourseMap, 1, 'arenberg-forest', 1250],
] as const) {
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
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(80));
        await capture('opening');
        // Keep the fake bike live through each whole-second race update.
        for (let second = 1; second <= map.plan.segments[0]!.duration + 1; second++) {
          const work = second > map.plan.segments[0]!.duration;
          await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(work ? 85 : 80));
          await page.clock.fastForward(1000);
          if (second === busySecond) {
            if (offset) await worldRide.startAt(offset);
            await capture('busy');
            if (offset) await worldRide.startAt(0);
          }
        }
        await page.clock.runFor(100);
        await expect(race.intervalLabel).toHaveText('Work');
        await capture('effort');
        const work = map.plan.segments[1]!;
        await expect(race.interval).toContainText(
          work.cadenceAim + ' rpm · Target resistance ' + work.level,
        );
        await expect(race.boardTitle).toBeVisible();
        const track = async () =>
          (await music.tracks()).find((t) => t.src === 'music/' + map.world + '.ogg');
        await expect.poll(track).toMatchObject({ paused: false, volume: 0.5 });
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
        await expect.poll(track).toMatchObject({ paused: true });
      } finally {
        await cdp.detach();
      }
    },
  );
}
