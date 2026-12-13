// Veleta (#2241). Each moving landmark follows the ride clock while it is in view.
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

test.describe('Pico Veleta on a touch tablet', () => {
  test.use({
    viewport: { width: 1024, height: 768 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 1,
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
      const { breaks, white } = await page.evaluate(async (data) => {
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
        return { breaks, white };
      }, frame.toString('base64'));
      expect.soft(breaks, 'no hard sky seam at ' + metres + ' m').toBeLessThan(145);
      if (metres === 15260)
        expect.soft(white, 'silver observatories above the ridge').toBeGreaterThan(2500);
    }
  });
});
