// Valparaiso (#2239). Each moving landmark follows the ride clock while it is in view.
import { valparaisoCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(valparaisoCourseMap, [
    ['El Peral ascensor', 10350, 'ascensorClimb'],
    ['Valparaíso trolleybus', 20140, 'trolleyTravel'],
    ['Cerro Alegre dog', 14820, 'dogTravel'],
  ]),
);

test('the stair flights, green trolley and blue gantries are visible from the saddle', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(valparaisoCourseMap, 5180, { page, api, bluetooth, worldRide });
  for (const metres of [5180, 14820, 20140, 26410]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const data = (await race.chasePreview()).toString('base64');
    // Check broad colour regions in the rider's field of view, independent of GPU resolution.
    const { chalk, keyRows, red, green, blue } = await page.evaluate(async (jpeg) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(jpeg), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 400;
      canvas.height = 225;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 400, 225);
      image.close();
      const pixels = ctx.getImageData(0, 0, 275, 225).data;
      let chalk = 0;
      let keyRows = 0;
      let red = 0;
      let green = 0;
      let blue = 0;
      for (let y = 53; y < 176; y++) {
        let pale = 0;
        let dark = 0;
        for (let x = 25; x < 275; x++) {
          const i = 4 * (y * 275 + x);
          const r = pixels[i]!;
          const g = pixels[i + 1]!;
          const b = pixels[i + 2]!;
          // Match adjacent light/dark keys on the shaded flight, excluding sky and shop fronts.
          if (
            x >= 151 &&
            x < 197 &&
            y >= 80 &&
            y < 127 &&
            Math.max(r, g, b) - Math.min(r, g, b) < 26
          ) {
            if (r > 164 && g > 160 && b > 155) pale++;
            if (r < 77 && g < 77 && b < 77) dark++;
          }
          if (x < 191 && r > 162 && g < r * 0.61 && b < r * 0.67 && y > 91) red++;
          if (g > r + 32 && g > b + 12 && g > 64 && y > 88) green++;
          if (b > r + 52 && b > g + 21 && r < 95) blue++;
        }
        chalk += pale;
        if (pale >= 4 && dark >= 2) keyRows++;
      }
      return { chalk, keyRows, red, green, blue };
    }, data);
    if (metres === 5180) {
      expect.soft(chalk, 'white piano stair').toBeGreaterThan(185);
      expect.soft(keyRows, 'black keys beside white steps').toBeGreaterThan(5);
    }
    if (metres === 14820) expect.soft(red, 'painted steps and café').toBeGreaterThan(95);
    if (metres === 20140) expect.soft(green, 'green trolley').toBeGreaterThan(55);
    if (metres === 26410) expect.soft(blue, 'blue port cranes').toBeGreaterThan(100);
  }
});
