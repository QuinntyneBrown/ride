import { mkdir, writeFile } from 'node:fs/promises';
import { graniteCourseMap } from '../fixtures/course';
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

test('Climb the granite north face through stacked hairpins to the col', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, graniteCourseMap.id, 'mode=solo', {
    catalogue: [graniteCourseMap],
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
  await mkdir('../docs/screenshots/col-du-granit', { recursive: true });
  const version = process.env['GRANITE_CAPTURE'] ?? 'after';
  for (const [name, km] of [
    ['forest', 0.08],
    ['hairpins', 3.68],
    ['face', 6.24],
    ['gully', 9.13],
    ['parapet', 12.51],
    ['saddle', 15.95],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      await page.clock.fastForward(1000);
    }
    // Capture the submitted frame with the ride clock held at this chainage. Resuming
    // for a screenshot lets a loaded browser travel metres beyond the reference position.
    await page.clock.runFor(34);
    const capture = async (path: string): Promise<void> => {
      const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91, clip });
      await writeFile(path, Buffer.from(frame.data, 'base64'));
    };
    await capture('../docs/screenshots/col-du-granit/' + version + '-' + name + '.jpg');
    if (version === 'after' && (name === 'saddle' || name === 'forest')) {
      const asset = name === 'saddle' ? 'col-du-granit-photo.jpg' : 'col-du-granit.jpg';
      await saveChasePreview(race, asset);
    }
  }
  await cdp.detach();
});
