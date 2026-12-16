// Valais (#2238). Each moving landmark follows the ride clock while it is in view.
import { valaisCourseMap } from './fixtures/course';
import type { Page } from '@playwright/test';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(valaisCourseMap, [
    ['Valais PostBus', 8920, 'busTravel'],
    ['Hérens grazing cow', 6730, 'grazingAngle'],
    ['Hérens cowbell', 6730, 'bellAngle'],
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
    let left = 0,
      right = 0,
      flowers = 0,
      sky = 0,
      coach = 0,
      geraniums = 0,
      chairs = 0;
    for (let y = 0; y < 355; y++) {
      let leftLine = false,
        rightLine = false;
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 200 && r > 167 && g > 165 && b > 144 && Math.abs(r - b) < 55) {
          if (x < 254) leftLine = true;
          if (x > 386) rightLine = true;
        }
        if (y > 197 && Math.abs(x - 320) > 90 && r > 150 && b > 92 && g + 46 < r && g + 9 < b)
          flowers++;
        if (x < 303 && y > 113 && y < 273 && r > 187 && g > 117 && b + 70 < g && r > g + 12)
          coach++;
        if (y < 212 && x < 275 && r > 152 && g + 91 < r && b + 87 < r) geraniums++;
        if (y < 155 && r < 81 && b > 129 && b > g + 87) chairs++;
        if (y < 24 && x > 207 && x < 432 && b >= 114 && b > r + 39) sky++;
      }
      if (leftLine) left++;
      if (rightLine) right++;
    }
    return { left, right, flowers, sky, coach, geraniums, chairs };
  }, frame.toString('base64'));
}

test('summer flowers stay off the two road lines and sky covers the lift', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(valaisCourseMap, 140, { api, bluetooth, page, worldRide });
  const meadow = await picture(page, await race.chasePreview());
  expect.soft(meadow.left, 'white line to the left').toBeGreaterThan(58);
  expect.soft(meadow.right, 'white line to the right').toBeGreaterThan(58);
  expect.soft(meadow.flowers, 'pink flowers outside the road').toBeGreaterThan(42);
  await worldRide.startAt(4650);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4650, 0);
  const lift = await picture(page, await race.chasePreview());
  expect.soft(lift.sky, 'blue sky above the cables').toBeGreaterThan(2850);
});

test('Valais red balconies, idle blue chairs and yellow postal bus in the opposite lane', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(valaisCourseMap, 2350, { api, bluetooth, page, worldRide });
  const chalet = await picture(page, await race.chasePreview());
  expect.soft(chalet.geraniums, 'red geraniums on the left gallery').toBeGreaterThan(180);
  await worldRide.startAt(4650);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4650, 0);
  const piste = await picture(page, await race.chasePreview());
  expect.soft(piste.chairs, 'blue seats overhead').toBeGreaterThan(95);
  await worldRide.startAt(8920);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(8920, 0);
  const junction = await picture(page, await race.chasePreview());
  expect.soft(junction.coach, 'postal yellow to the left of the rider').toBeGreaterThan(225);
});
