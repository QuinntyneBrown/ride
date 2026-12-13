// Venice Beach (#2243). Each moving landmark follows the ride clock while it is in view.
import { veniceBeachCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veniceBeachCourseMap, [
    ['Venice bowl skater', 2640, 'skaterTravel'],
    ['boardwalk guitarist', 3810, 'strumAngle'],
    ['Pacific Park gondola', 6770, 'gondolaHeight'],
  ]),
);

test('the weight pen, skatepark lawn and West Coaster stand out from the bike path', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(veniceBeachCourseMap, 140, { page, api, bluetooth, worldRide });
  // Use broad regions of the rider view rather than exact screenshot matches.
  for (const metres of [140, 2640, 6770, 6850]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const data = (await race.chasePreview()).toString('base64');
    const { blue, turf, yellow, paving } = await page.evaluate(async (jpeg) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(jpeg), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 240;
      canvas.height = 135;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 240, 135);
      const pixels = ctx.getImageData(0, 0, 240, 135).data;
      let blue = 0;
      let turf = 0;
      let yellow = 0;
      for (let x = 0; x < 149; x++) {
        for (let y = 26; y < 115; y++) {
          const i = 4 * (y * 240 + x);
          const r = pixels[i]!;
          const g = pixels[i + 1]!;
          const b = pixels[i + 2]!;
          if (b > r + 45 && b > g + 19 && r < 100) blue++;
          if (y > 57 && g > b + 30 && g > r + 4) turf++;
        }
      }
      canvas.width = 800;
      canvas.height = 450;
      // Thin rails lose their colour at thumbnail resolution. Isolate the strip above the deck.
      ctx.drawImage(image, 0, 0, 800, 450);
      image.close();
      const pier = ctx.getImageData(243, 119, 308, 62).data;
      for (let i = 0; i < pier.length; i += 4) {
        const r = pier[i]!;
        const g = pier[i + 1]!;
        const b = pier[i + 2]!;
        if (r > 118 && r > g + 5 && g > 91 && b < g - 34 && r < g + 70) yellow++;
      }
      const path = ctx.getImageData(286, 379, 54, 28).data;
      let total = 0;
      for (let i = 0; i < path.length; i += 4) total += path[i + 1]!;
      return { blue, turf, yellow, paving: total / (path.length / 4) };
    }, data);
    if (metres === 140) expect.soft(blue, 'blue gym enclosure').toBeGreaterThan(40);
    if (metres === 2640) expect.soft(turf, 'grass by the bowls').toBeGreaterThan(100);
    if (metres === 6770) expect.soft(yellow, 'coaster above the pier').toBeGreaterThan(180);
    if (metres === 6850) expect.soft(paving, 'path in the shadow of the pier').toBeLessThan(122);
  }
});
