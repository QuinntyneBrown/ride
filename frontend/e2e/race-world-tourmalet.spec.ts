// Col du Tourmalet (#2233). Each moving landmark follows the ride clock while it is in view.
import { tourmaletCourseMap } from './fixtures/course';
import type { Page } from '@playwright/test';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tourmaletCourseMap, [
    ['Tourmalet devil', 2170, 'devilStride'],
    ['Basque roadside flag', 8640, 'flagWave'],
    ['La Mongie lift chair', 140, 'chairTravel'],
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
    let grass = 0,
      sky = 0,
      dome = 0;
    for (let y = 0; y < 355; y++) {
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 130 && g > r + 10 && g > b + 18) grass++;
        if (x > 435 && y < 58 && b > r + 31) sky++;
        // Neutral white over the ridge. The high clouds are blue-tinted.
        if (
          x > 156 &&
          x < 321 &&
          y > 76 &&
          y < 181 &&
          r > 222 &&
          g > 221 &&
          b > 219 &&
          Math.abs(g - r) < 11
        )
          dome++;
      }
    }
    return { grass, sky, dome };
  }, frame.toString('base64'));
}

test('Tourmalet scenery clears the sky and shows summer pasture below Pic du Midi', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(tourmaletCourseMap, 4320, { api, bluetooth, page, worldRide });
  const pasture = await picture(page, await race.chasePreview());
  expect.soft(pasture.grass, 'summer pasture').toBeGreaterThan(4800);
  await worldRide.startAt(6650);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(6650, 0);
  const ridge = await picture(page, await race.chasePreview());
  expect.soft(ridge.dome, 'white domes on the left').toBeGreaterThan(62);
  await worldRide.startAt(8640);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(8640, 0);
  const turn = await picture(page, await race.chasePreview());
  expect.soft(turn.sky, 'blue sky above the right bank').toBeGreaterThan(3100);
});
