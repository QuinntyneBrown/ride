import { mkdir, writeFile } from 'node:fs/promises';
import { blueMountainsCourseMap } from '../fixtures/course';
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

test('Climb from the coffee works at Mavis Bank through misty Jamaican switchbacks', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  test.setTimeout(12 * 60_000);
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, blueMountainsCourseMap.id, 'mode=solo', {
    catalogue: [blueMountainsCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const cdp = await page.context().newCDPSession(page);
  await mkdir('../docs/screenshots/blue-mountains-jamaica', { recursive: true });
  const version = process.env['BLUEMOUNTAINS_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['works', 0.054],
    ['terraces', 0.572],
    ['sound', 1.482],
    ['hairpin', 3.539],
    ['village', 6.286],
    ['peak', 12.9],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      // The baseline integrates distance on animation frames and caps each step at
      // 250 ms. Keep it in step with the HUD when advancing the simulated clock.
      if (version === 'before') {
        for (let frame = 0; frame < 5; frame++) await page.clock.fastForward(200);
      } else {
        // The authored course reads the same physical race distance as the HUD.
        await page.clock.fastForward(1000);
      }
    }
    // Capture the submitted frame with the ride clock held at this chainage. Resuming
    // for a screenshot lets a loaded browser travel metres beyond the reference position.
    await page.clock.runFor(34);
    const capture = async (path: string): Promise<void> => {
      const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91 });
      await writeFile(path, Buffer.from(frame.data, 'base64'));
    };
    await capture('../docs/screenshots/blue-mountains-jamaica/' + version + '-' + name + '.jpg');
    if (version === 'after' && (name === 'works' || name === 'peak')) {
      const asset =
        name === 'works' ? 'blue-mountains-jamaica-photo.jpg' : 'blue-mountains-jamaica.jpg';
      await saveChasePreview(race, asset);
    }
  }
  await cdp.detach();
});
