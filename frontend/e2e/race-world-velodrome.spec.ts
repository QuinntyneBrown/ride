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
      skylights = 0,
      ribbon = 0,
      pens = 0,
      lamp = 0,
      stripeRows = 0;
    for (let y = 0; y < 355; y++) {
      let stripe = false;
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y >= 190 && x < 300 && b > r + 30 && b > g + 8 && b > 95) apron++;
        if (y >= 190 && x > 275 && r > 90 && r > g + 49 && r > b + 39) stripe = true;
        if (y < 85 && r > 232 && g > 232 && b > 201) skylights++;
        if (y < 195 && g > 176 && b > 208 && r < 128) ribbon++;
        if (y > 96 && y < 244 && x < 292 && r > 150 && g < 82 && b > 56) pens++;
        if (x < 230 && y > 65 && y < 268 && r > 225 && g > 146 && b < 119) lamp++;
      }
      if (stripe) stripeRows++;
    }
    return { apron, stripeRows, skylights, ribbon, pens, lamp };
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

test('the race lights, team pens and lap display are visible from the boards', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(leeValleyCourseMap, 510, { api, bluetooth, page, worldRide });
  const view = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    return inspectTrack(page, await race.chasePreview());
  };
  expect.soft((await view(4690)).skylights, 'rooflights above the pursuit').toBeGreaterThan(420);
  expect.soft((await view(6300)).ribbon, 'illuminated rail at the stands').toBeGreaterThan(130);
  expect.soft((await view(3140)).pens, 'team bays on the left').toBeGreaterThan(530);
  expect.soft((await view(8510)).lamp, 'amber lap digits by the bell').toBeGreaterThan(35);
});
