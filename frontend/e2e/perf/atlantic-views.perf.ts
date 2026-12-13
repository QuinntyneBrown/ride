import { atlanticRoadCourseMap } from '../fixtures/course';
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

test('The Atlantic causeway, Storseisundet crest and the fishing walkway', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, atlanticRoadCourseMap.id, 'mode=solo', {
    catalogue: [atlanticRoadCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const version = process.env['ATLANTIC_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['causeway', 0.08],
    ['rorbu', 0.33],
    ['cantilever', 0.88],
    ['approach', 1.09],
    ['crest', 1.31],
    ['fishing', 3.58],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      // The baseline integrates distance on animation frames and caps each step at
      // 250 ms. Keep it in step with the HUD when advancing the simulated clock.
      for (let frame = 0; frame < 5; frame++) await page.clock.fastForward(200);
    }
    await page.clock.resume();
    // Let the browser present the animated rider on its own clock at each viewpoint.
    await page.evaluate(
      () =>
        new Promise<void>((resolve) => {
          requestAnimationFrame(() => requestAnimationFrame(() => resolve()));
        }),
    );
    await page.screenshot({
      path: '../docs/screenshots/atlantic-ocean-road/' + version + '-' + name + '.jpg',
      quality: 88,
    });
    if (version === 'after' && (name === 'causeway' || name === 'approach')) {
      const asset =
        name === 'causeway' ? 'atlantic-ocean-road-photo.jpg' : 'atlantic-ocean-road.jpg';
      await saveChasePreview(race, asset);
    }
    const current = await page.evaluate(() => Date.now());
    await page.clock.pauseAt(current + 1000);
  }
});
