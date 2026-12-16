// Tempelhof Field (#2229). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { tempelhofCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tempelhofCourseMap, [
    ['Tempelhof kite canopy', 4910, 'kiteBank'],
    ['Allmende park runner', 7160, 'runnerStride'],
    ['Tempelhof windsock', 12640, 'windsockYaw'],
  ]),
);

// Check broad regions of the actual chase render, away from the centre rider.
// The screen proportions are fixed here, but samples span many pixels to
// tolerate small differences between WebGL and WebGPU antialiasing.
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
    let bars = 0,
      ribbon = 0,
      wing = 0,
      scarlet = 0,
      gold = 0,
      blue = 0;
    for (let y = 5; y < 384; y++) {
      for (let x = 0; x < 512; x++) {
        if (Math.abs(x - 256) < 28 && y > 150) continue;
        const i = (y * 512 + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 212 && r > 182 && g > 172 && b > 151) bars++;
        if (y > 190 && r > 157 && r > 1.38 * g && b > 1.05 * g) ribbon++;
        if (y < 150 && r > 177 && g > 116 && g > 1.6 * b && r > 1.07 * g) wing++;
        if (y > 75 && y < 245 && r > 135 && r > 1.78 * g && r > 1.5 * b) scarlet++;
        if (y > 90 && y < 255 && r > 172 && g > 127 && g > 1.79 * b && r > g) gold++;
        if (y > 135 && y < 238 && b > 103 && b > 1.85 * r && b > 1.22 * g) blue++;
      }
    }
    return { bars, ribbon, wing, scarlet, gold, blue };
  }, frame.toString('base64'));
}

test.describe('Tempelhof street views', () => {
  test.use({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });

  test('old runway bars and the new pink park trail are visible from the saddle', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(tempelhofCourseMap, 120, { api, bluetooth, page, worldRide });
    const strip = await coverage(page, await race.chasePreview());
    expect.soft(strip.bars, 'white threshold keys').toBeGreaterThan(1150);
    expect.soft(strip.ribbon, 'pink recreational dashes').toBeGreaterThan(65);
  });

  test('yellow foil and red park pavilion mark distinct stretches', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(tempelhofCourseMap, 4910, { api, bluetooth, page, worldRide });
    const kite = await coverage(page, await race.chasePreview());
    await worldRide.startAt(7160);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(7160, 0);
    const garden = await coverage(page, await race.chasePreview());
    expect.soft(kite.wing, 'amber fabric overhead').toBeGreaterThan(260);
    expect.soft(garden.scarlet, 'red cabin at the garden approach').toBeGreaterThan(390);
  });

  test('striped circus peaks and retired airliner stand above the grass', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(tempelhofCourseMap, 9520, { api, bluetooth, page, worldRide });
    const tents = await coverage(page, await race.chasePreview());
    await worldRide.startAt(12640);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(12640, 0);
    const taxi = await coverage(page, await race.chasePreview());
    expect.soft(tents.gold, 'yellow canvas').toBeGreaterThan(150);
    expect.soft(tents.scarlet, 'red tent stripes').toBeGreaterThan(85);
    expect.soft(taxi.blue, 'blue paint under aircraft windows').toBeGreaterThan(90);
    expect.soft(taxi.gold, 'yellow gate sign alongside the road').toBeGreaterThan(110);
  });
});
