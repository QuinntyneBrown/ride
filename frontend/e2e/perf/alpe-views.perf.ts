import { alpeCourseMap } from '../fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';
import { saveChasePreview } from './chase-preview';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

test('Alpe d’Huez from the valley, Dutch Corner and ski station', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, alpeCourseMap.id, 'mode=solo', {
    catalogue: [alpeCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const version = process.env['ALPE_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['valley', 0.1],
    ['dutch-corner', 4.86],
    ['church', 4.9],
    ['station', 7.02],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      // The baseline integrates distance on animation frames and caps each step at
      // 250 ms. Keep it in step with the HUD when advancing the simulated clock.
      for (let frame = 0; frame < 5; frame++) await page.clock.fastForward(200);
    }
    await page.clock.resume();
    await page.screenshot({
      path: '../docs/screenshots/alpe/' + version + '-' + name + '.jpg',
      quality: 88,
    });
    if (version === 'after' && (name === 'valley' || name === 'station')) {
      const asset = name === 'valley' ? 'alpe-dhuez-photo.jpg' : 'alpe-dhuez.jpg';
      await saveChasePreview(race, asset);
    }
    const current = await page.evaluate(() => Date.now());
    await page.clock.pauseAt(current + 1000);
  }
});
