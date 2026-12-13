import { mkdir, writeFile } from 'node:fs/promises';
import { cabotCourseMap } from '../fixtures/course';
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

test('Ride from Chéticamp over French Mountain and MacKenzie Mountain to Pleasant Bay', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, cabotCourseMap.id, 'mode=solo', {
    catalogue: [cabotCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  test.setTimeout(10 * 60_000);
  const cdp = await page.context().newCDPSession(page);
  await mkdir('../docs/screenshots/cabot-trail', { recursive: true });
  const version = process.env['CABOT_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['cheticamp', 0.08],
    ['cut', 2.24],
    ['french', 7.32],
    ['plateau', 10.46],
    ['valley', 13.84],
    ['mackenzie', 19.55],
    ['pleasant', 24.46],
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
    await capture('../docs/screenshots/cabot-trail/' + version + '-' + name + '.jpg');
    if (version === 'after' && (name === 'french' || name === 'pleasant')) {
      const asset = name === 'french' ? 'cabot-trail-photo.jpg' : 'cabot-trail.jpg';
      await saveChasePreview(race, asset);
    }
  }
  await cdp.detach();
});
