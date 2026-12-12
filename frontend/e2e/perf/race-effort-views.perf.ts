import { writeFile } from 'node:fs/promises';
import { adelaideCourseMap, aguascalientesCourseMap } from '../fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

for (const [issue, map, busySecond] of [
  [2455, adelaideCourseMap, 26],
  [2456, aguascalientesCourseMap, 10],
] as const) {
  test(
    map.name + ' at the start, busiest stretch and change of pace',
    async ({ api, bluetooth, page, worldRide }) => {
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
        await race.board.evaluate(async (board) => {
          await Promise.all(board.getAnimations({ subtree: true }).map((a) => a.finished));
        });
        const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91 });
        await writeFile(
          '../docs/screenshots/' + map.world + '/' + issue + '-' + version + '-' + name + '.jpg',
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
          if (second === busySecond) await capture('busy');
        }
        await page.clock.runFor(100);
        await expect(race.intervalLabel).toHaveText('Work');
        await capture('effort');
      } finally {
        await cdp.detach();
      }
    },
  );
}
