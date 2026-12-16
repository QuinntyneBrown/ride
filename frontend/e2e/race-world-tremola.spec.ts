// Tremola (#2234). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { tremolaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tremolaCourseMap, [
    ['Tremola PostAuto', 8460, 'busTravel'],
    ['Tremola classic car', 8360, 'tourerTravel'],
    ['Gotthard climbing cyclist', 140, 'pedalAngle'],
  ]),
);

// Count broad colour regions in real ride captures, clear of the centre rider.
async function landmarks(page: Page, frame: Buffer) {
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
    let rose = 0,
      torrent = 0,
      gold = 0,
      lake = 0,
      scarlet = 0;
    for (let y = 20; y < 384; y++) {
      for (let x = 0; x < 512; x++) {
        const i = (512 * y + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 309 && Math.abs(x - 256) < 54 && r > 110 && r > 1.21 * g && r > 1.29 * b) rose++;
        if (y > 174 && Math.abs(x - 256) < 22) continue;
        if (x < 175 && y > 166 && y < 285 && g > 100 && g > 1.48 * r && b > 1.38 * r && g > 0.9 * b)
          torrent++;
        if (
          x > 270 &&
          x < 365 &&
          y > 93 &&
          y < 205 &&
          r > 164 &&
          g > 102 &&
          g > 1.34 * b &&
          r > g * 1.075
        )
          gold++;
        if (x < 172 && y > 164 && y < 270 && b > 112 && b > 1.65 * r && b > 1.13 * g) lake++;
        if (x > 267 && x < 344 && y < 150 && r > 155 && r > g * 1.67 && r > b * 1.65) scarlet++;
      }
    }
    return { rose, torrent, gold, lake, scarlet };
  }, frame.toString('base64'));
}

test.describe('Tremola street views', () => {
  test.use({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });

  test('the porphyry centre course and hillside stream read from the saddle', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(tremolaCourseMap, 140, { api, bluetooth, page, worldRide });
    const road = await landmarks(page, await race.chasePreview());
    await worldRide.startAt(4610);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4610, 0);
    const bridge = await landmarks(page, await race.chasePreview());
    expect.soft(road.rose, 'single pink course under rear wheel').toBeGreaterThan(160);
    expect.soft(bridge.torrent, 'turquoise Ticino on the left').toBeGreaterThan(840);
  });

  test('a yellow PostAuto fills the oncoming lane', async ({ api, bluetooth, page, worldRide }) => {
    const race = await enterCourse(tremolaCourseMap, 8460, { api, bluetooth, page, worldRide });
    const traffic = await landmarks(page, await race.chasePreview());
    expect(traffic.gold, 'bonnet and coach body').toBeGreaterThan(240);
  });

  test('red Swiss flags stand above the blue summit lake', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(tremolaCourseMap, 10690, { api, bluetooth, page, worldRide });
    const summit = await landmarks(page, await race.chasePreview());
    expect.soft(summit.lake, 'lake below the horizon').toBeGreaterThan(1800);
    expect.soft(summit.scarlet, 'Swiss flags').toBeGreaterThan(140);
  });
});
