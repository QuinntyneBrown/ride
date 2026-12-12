import { mkdir, writeFile } from 'node:fs/promises';
import { bundCourseMap } from '../fixtures/course';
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

test('Ride Shanghai’s golden waterfront past the Peace Hotel to Waibaidu Bridge', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, bundCourseMap.id, 'mode=solo', {
    catalogue: [bundCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  test.setTimeout(10 * 60_000);
  const cdp = await page.context().newCDPSession(page);
  await mkdir('../docs/screenshots/the-bund-shanghai', { recursive: true });
  const version = process.env['BUND_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['promenade', 0.07],
    ['customs', 0.48],
    ['pudong', 0.81],
    ['hotel', 1.24],
    ['park', 1.59],
    ['bridge', 1.86],
    ['boulevard', 2.74],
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
    await capture('../docs/screenshots/the-bund-shanghai/' + version + '-' + name + '.jpg');
    if (version === 'after' && (name === 'pudong' || name === 'bridge')) {
      const asset = name === 'pudong' ? 'the-bund-shanghai-photo.jpg' : 'the-bund-shanghai.jpg';
      await saveChasePreview(race, asset);
    }
  }
  await cdp.detach();
});
