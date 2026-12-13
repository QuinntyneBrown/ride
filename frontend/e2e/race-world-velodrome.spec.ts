// Lee Valley Velodrome (#2242). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { leeValleyCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

async function inspectTrack(page: Page, frame: Buffer) {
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
    let apron = 0,
      stripeRows = 0;
    for (let y = 190; y < 355; y++) {
      let stripe = false;
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (x < 300 && b > r + 30 && b > g + 8 && b > 95) apron++;
        if (x > 275 && r > 90 && r > g + 49 && r > b + 39) stripe = true;
      }
      if (stripe) stripeRows++;
    }
    return { apron, stripeRows };
  }, frame.toString('base64'));
}

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(leeValleyCourseMap, [
    ['pursuit rider', 1580, 'pedalAngle'],
    ['infield roller', 3140, 'rollerAngle'],
    ['lap bell', 8510, 'bellSwing'],
  ]),
);

test('the chase stays above the boards on both banks', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(leeValleyCourseMap, 1580, { api, bluetooth, page, worldRide });
  for (const metres of [1580, 4690, 6300]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const view = await inspectTrack(page, await race.chasePreview());
    expect.soft(view.apron, 'blue apron at ' + metres).toBeGreaterThan(900);
    expect.soft(view.stripeRows, 'sprinters’ line at ' + metres).toBeGreaterThan(35);
  }
});
