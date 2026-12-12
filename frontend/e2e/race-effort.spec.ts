// L2-064, L2-166. Stage targets stay separate from the bike's readings.
import { adelaideCourseMap, aguascalientesCourseMap } from './fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, targetResistanceWrite } from './fixtures/echelon';
import { startRace } from './fixtures/race';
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
}
