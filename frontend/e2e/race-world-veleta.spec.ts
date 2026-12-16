// Veleta (#2241). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { veletaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veletaCourseMap, [
    ['Pradollano lift cabin', 140, 'cabinHeight'],
    ['Veleta radio dish', 15260, 'dishAzimuth'],
    ['Veleta climbing cyclist', 24980, 'pedalAngle'],
  ]),
);

// Inspect the rider’s actual chase frame at a common resolution.
async function roadside(page: Page, frame: Buffer) {
  return page.evaluate(async (data) => {
    const image = await createImageBitmap(
      new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
    );
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 384;
    const ctx = canvas.getContext('2d')!;
    ctx.drawImage(image, 0, 0, 512, 384);
    image.close();
    const pixels = ctx.getImageData(0, 0, 512, 384).data;
    // An exposed edge across the sky makes the red channel jump from deep
    // blue to white within two rows. A gradient can change over many rows.
    let breaks = 0;
    for (let x = 60; x < 452; x++) {
      for (let y = 2; y < 108; y++) {
        const i = (y * 512 + x) * 4;
        if (Math.abs(pixels[i]! - pixels[i - 4096]!) > 75) {
          breaks++;
          break;
        }
      }
    }
    let white = 0;
    for (let y = 83; y < 225; y++) {
      for (let x = 40; x < 430; x++) {
        const i = 4 * (512 * y + x);
        if (pixels[i]! > 185 && pixels[i + 1]! > 195 && pixels[i + 2]! > 207) white++;
      }
    }
    let scarlet = 0,
      gold = 0,
      lake = 0;
    for (let i = 108 * 512 * 4; i < 280 * 512 * 4; i += 4) {
      const r = pixels[i]!,
        g = pixels[i + 1]!,
        b = pixels[i + 2]!;
      if (r > 120 && r > 1.9 * g && r > 1.55 * b) scarlet++;
      if (i > 512 * 4 * 159 && b > g && g > r * 1.27 && b > r + 35 && g > 64) lake++;
      if (r > 125 && g > 88 && r > 1.1 * g && g > 1.88 * b) gold++;
    }
    return { scarlet, gold, breaks, white, lake };
  }, frame.toString('base64'));
}

test.describe('Pico Veleta on a touch tablet', () => {
  test.use({
    viewport: { width: 1024, height: 768 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 1,
  });

  test('the plaza with red parasols gives way to yellow broom at the switchbacks', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(veletaCourseMap, 140, { api, page, bluetooth, worldRide });
    const plaza = await roadside(page, await race.chasePreview());
    await worldRide.startAt(5470);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(5470, 0);
    const bends = await roadside(page, await race.chasePreview());
    expect.soft(plaza.scarlet).toBeGreaterThan(280);
    expect.soft(bends.scarlet).toBeLessThan(plaza.scarlet / 2);
    expect.soft(bends.gold).toBeGreaterThan(140);
  });

  test('the raised barrier marks the last climb to the glacial lake', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(veletaCourseMap, 20610, { page, api, bluetooth, worldRide });
    const approach = await roadside(page, await race.chasePreview());
    await worldRide.startAt(24980);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(24980, 0);
    const ridge = await roadside(page, await race.chasePreview());
    expect.soft(approach.scarlet, 'the arm is visible above the gravel').toBeGreaterThan(110);
    expect.soft(ridge.lake, 'water lies below the snowy ridge').toBeGreaterThan(1250);
  });

  test('one sky above the observatory and the Granada overlook', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(veletaCourseMap, 15260, { api, bluetooth, page, worldRide });
    for (const metres of [15260, 10620]) {
      await worldRide.startAt(metres);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
      const frame = await race.chasePreview();
      const { breaks, white } = await roadside(page, frame);
      expect.soft(breaks, 'no hard sky seam at ' + metres + ' m').toBeLessThan(145);
      if (metres === 15260)
        expect.soft(white, 'silver observatories above the ridge').toBeGreaterThan(2500);
    }
  });
});
