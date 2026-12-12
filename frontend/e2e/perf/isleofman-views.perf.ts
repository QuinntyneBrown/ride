import { mkdir, writeFile } from 'node:fs/promises';
import { isleofmanCourseMap } from '../fixtures/course';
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

test('Ride the A18 over Snaefell and under the Bungalow footbridge', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, isleofmanCourseMap.id, 'mode=solo', {
    catalogue: [isleofmanCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  test.setTimeout(25 * 60_000);
  const cdp = await page.context().newCDPSession(page);
  // CDP screenshots inherit the desktop backing scale in headed Chromium on Retina.
  // Calibrate the capture against the emulated viewport once, with the race clock held.
  const calibration = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const viewport = page.viewportSize()!;
  const scale = viewport.width / Buffer.from(calibration.data, 'base64').readUInt32BE(16);
  const clip = { x: 0, y: 0, width: viewport.width, height: viewport.height, scale };
  await mkdir('../docs/screenshots/isle-of-man-mountain-course', { recursive: true });
  const version = process.env['ISLEOFMAN_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['walls', 0.08],
    ['snaefell', 1.81],
    ['tram', 3.54],
    ['footbridge', 3.87],
    ['creg', 6.1],
    ['sea', 7.41],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      // The baseline integrates distance on animation frames and caps each step at
      // 250 ms. Keep it in step with the HUD when advancing the simulated clock.
      if (version === 'before') {
        for (let frame = 0; frame < 4; frame++) await page.clock.fastForward(250);
      } else {
        // The authored course reads the same physical race distance as the HUD.
        await page.clock.fastForward(1000);
      }
    }
    // Capture the submitted frame with the ride clock held at this chainage. Resuming
    // for a screenshot lets a loaded browser travel metres beyond the reference position.
    await page.clock.runFor(34);
    const capture = async (path: string): Promise<void> => {
      const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91, clip });
      await writeFile(path, Buffer.from(frame.data, 'base64'));
    };
    await capture(
      '../docs/screenshots/isle-of-man-mountain-course/' + version + '-' + name + '.jpg',
    );
    if (version === 'after' && (name === 'sea' || name === 'walls')) {
      const asset =
        name === 'sea'
          ? 'isle-of-man-mountain-course-photo.jpg'
          : 'isle-of-man-mountain-course.jpg';
      await saveChasePreview(race, asset);
    }
  }
  await cdp.detach();
});
