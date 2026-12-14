// Teotihuacán (#2230). Each moving landmark follows the ride clock while it is in view.
import { teotihuacanCourseMap } from './fixtures/course';
import type { Page } from '@playwright/test';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(teotihuacanCourseMap, [
    ['Teotihuacán balloon basket', 12780, 'basketHeight'],
    ['Teotihuacán stair visitor', 8480, 'stairStep'],
    ['Teotihuacán hat vendor', 17450, 'hatLift'],
  ]),
);

// Sample the rendered chase at a fixed size, independent of the tablet pixel ratio.
async function picture(page: Page, frame: Buffer) {
  return page.evaluate(async (data) => {
    const image = await createImageBitmap(
      new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
    );
    const canvas = document.createElement('canvas');
    canvas.width = 640;
    canvas.height = 360;
    const ctx = canvas.getContext('2d')!;
    ctx.drawImage(image, 0, 0, 640, 360);
    image.close();
    const pixels = ctx.getImageData(0, 0, 640, 360).data;
    let plants = 0,
      sky = 0,
      balloons = 0,
      craft = 0,
      stone = 0;
    for (let y = 0; y < 300; y++) {
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 100 && g > r + 8 && g > b + 13) plants++;
        if (y < 9 && x > 232 && x < 408 && b > r + 42) sky++;
        if (y < 145 && r > 155 && r > g + 58 && r > b + 65) balloons++;
        if (y > 92 && y < 235 && r > 131 && b > g + 17 && r > g + 40) craft++;
        // Dark stone in the upper part of each distant monument.
        if (y > 59 && y < 121 && x > 211 && x < 429 && b < 108 && g < 120 && r < 140) stone++;
      }
    }
    return { plants, sky, stone, balloons, craft };
  }, frame.toString('base64'));
}

test('Teotihuacán avenue has open sky, green verges and a raised silhouette at both pyramids', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(teotihuacanCourseMap, 4200, { api, bluetooth, page, worldRide });
  const avenue = await picture(page, await race.chasePreview());
  expect.soft(avenue.sky, 'sky over the avenue').toBeGreaterThan(1000);
  expect.soft(avenue.plants, 'green verges').toBeGreaterThan(700);
  for (const metres of [8480, 22050]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const plaza = await picture(page, await race.chasePreview());
    expect.soft(plaza.stone, 'monument at ' + metres).toBeGreaterThan(680);
  }
});

test('Teotihuacán dawn flight and vendors show bright balloon panels and woven colours', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(teotihuacanCourseMap, 12780, { api, bluetooth, page, worldRide });
  const sky = await picture(page, await race.chasePreview());
  expect.soft(sky.balloons, 'red and orange panels above the horizon').toBeGreaterThan(330);
  await worldRide.startAt(17450);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(17450, 0);
  const stalls = await picture(page, await race.chasePreview());
  expect.soft(stalls.craft, 'magenta threads across the market stalls').toBeGreaterThan(170);
});
