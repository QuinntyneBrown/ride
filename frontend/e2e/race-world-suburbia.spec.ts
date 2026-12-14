// L2-2222. Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { suburbiaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(suburbiaCourseMap, [
    ['Suburban lawn sprinkler', 2460, 'sprinklerAngle'],
    ['Suburban sprinkler drops', 2460, 'dropletHeight'],
    ['Suburban newspaper delivery', 3730, 'paperHeight'],
    ['Suburban paper spin', 3730, 'paperSpin'],
    ['Suburban porch neighbour', 4910, 'neighbourWave'],
    ['Suburban terrier', 4910, 'pawStride'],
  ]),
);

// Measure the visible chase frame at one resolution on every tablet.
async function colours(page: Page, frame: Buffer) {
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
    let leaves = 0,
      panes = 0,
      rail = 0,
      shadow = 0;
    for (let y = 0; y < 260; y++) {
      for (let x = 0; x < 640; x++) {
        const i = (640 * y + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (x > 160 && x < 480 && y < 80 && r > b + 36 && g > b + 8) leaves++;
        if (x > 145 && x < 485 && y > 200 && r < 70 && g < 74 && b < 88) shadow++;
        if (x < 290 && y > 65 && y < 185 && r > 212 && g > 132 && g < 223 && b < 145) panes++;
        if (x < 430 && y > 56 && y < 210 && g > r + 19 && b > r + 13 && g > b - 6) rail++;
      }
    }
    return { leaves, panes, rail, shadow };
  }, frame.toString('base64'));
}

test('Suburban Sunrise passes under autumn branches and lit porches to the teal bandstand', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(suburbiaCourseMap, 120, { api, bluetooth, page, worldRide });
  const canopy = await colours(page, await race.chasePreview());
  expect.soft(canopy.leaves, 'warm leaves over the middle of the road').toBeGreaterThan(900);
  expect.soft(canopy.shadow, 'shade across the foreground pavement').toBeGreaterThan(950);
  await worldRide.startAt(1190);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(1190, 0);
  const house = await colours(page, await race.chasePreview());
  expect.soft(house.panes, 'warm window light above the porch').toBeGreaterThan(100);
  await worldRide.startAt(6350);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(6350, 0);
  const green = await colours(page, await race.chasePreview());
  expect.soft(green.rail, 'teal woodwork inside the bend').toBeGreaterThan(180);
});
