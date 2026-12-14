// Mount Teide (#2227). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { teideCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(teideCourseMap, [
    ['Teide training cyclist', 5310, 'trainingCrank'],
    ['Teide cloud sea', 2780, 'tradeCloud'],
    ['Teide cable car', 10480, 'cabinTravel'],
  ]),
);

// Compare broad areas of the rendered chase view, away from the rider and
// HUD. Downsampling leaves room for antialiasing differences between GPUs.
async function coverage(page: Page, frame: Buffer) {
  return page.evaluate(async (base64) => {
    const image = await createImageBitmap(
      new Blob([Uint8Array.from(atob(base64), (c) => c.charCodeAt(0))]),
    );
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 384;
    const ctx = canvas.getContext('2d')!;
    ctx.drawImage(image, 0, 0, 512, 384);
    image.close();
    const pixels = ctx.getImageData(0, 0, 512, 384).data;
    const visible = { sky: 0, pine: 0, cloud: 0, cream: 0, stucco: 0, red: 0, cobalt: 0, white: 0 };
    for (let y = 4; y < 266; y++) {
      for (let x = 0; x < 512; x++) {
        if (Math.abs(x - 256) < 34 && y > 148) continue;
        const i = (y * 512 + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y < 119 && b > 140 && g > r + 24 && b > g + 15) visible.sky++;
        if (y < 185 && g > r + 6 && g > b + 12 && g > 42) visible.pine++;
        if (x < 205 && y > 98 && r > 185 && g > 191 && b > 190) visible.cloud++;
        if (x > 308 && y < 190 && r > 181 && g > 142 && r > b + 45) visible.cream++;
        if (x > 286 && y > 84 && y < 172 && r > 188 && g > 143 && r > b + 37) visible.stucco++;
        if (y > 128 && r > 128 && r > 1.8 * g && r > 1.6 * b) visible.red++;
        if (y > 65 && b > 115 && b > 2.8 * r && b > 1.64 * g) visible.cobalt++;
        if (y < 159 && r > 198 && g > 198 && b > 196) visible.white++;
      }
    }
    return visible;
  }, frame.toString('base64'));
}

test.describe('Mount Teide chase views', () => {
  test.use({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });

  test('daylight opens above the pines and cloud sea', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(teideCourseMap, 120, { api, bluetooth, page, worldRide });
    const woods = await coverage(page, await race.chasePreview());
    await worldRide.startAt(2780);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(2780, 0);
    const ridge = await coverage(page, await race.chasePreview());
    expect.soft(woods.sky, 'clear sky over the pine road').toBeGreaterThan(4700);
    expect.soft(woods.pine, 'Canary pine canopy').toBeGreaterThan(2600);
    expect.soft(ridge.sky, 'open sky above the inversion').toBeGreaterThan(19000);
    expect.soft(ridge.cloud, 'cloud tops below the ridge').toBeGreaterThan(800);
  });

  test('pumice and the chapel pick out separate bends', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(teideCourseMap, 5310, { api, bluetooth, page, worldRide });
    const cut = await coverage(page, await race.chasePreview());
    await worldRide.startAt(7930);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(7930, 0);
    const rocks = await coverage(page, await race.chasePreview());
    expect.soft(cut.cream, 'sunlit La Tarta pumice').toBeGreaterThan(520);
    expect.soft(rocks.stucco, 'ochre chapel and lodge').toBeGreaterThan(290);
  });

  test('the sky stays steady as the rider passes the roadcut', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(teideCourseMap, 5351, { api, bluetooth, page, worldRide });
    const before = await coverage(page, await race.chasePreview());
    await worldRide.startAt(5354);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(5354, 0);
    const after = await coverage(page, await race.chasePreview());
    expect(Math.abs(before.sky - after.sky), 'visible sky across three metres').toBeLessThan(2200);
  });

  test('the cable car passes the bloom below the white telescope ridge', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(teideCourseMap, 10480, { api, bluetooth, page, worldRide });
    const plain = await coverage(page, await race.chasePreview());
    await worldRide.startAt(13190);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(13190, 0);
    const ridge = await coverage(page, await race.chasePreview());
    expect.soft(plain.cobalt, 'blue tram above the lane').toBeGreaterThan(10);
    expect.soft(plain.red, 'tajinaste spikes').toBeGreaterThan(45);
    expect.soft(ridge.white, 'sunlit domes and VTT gallery').toBeGreaterThan(660);
  });
});
