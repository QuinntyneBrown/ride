// Verona (#2245). Each moving landmark follows the ride clock while it is in view.
import { veronaArenaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(veronaArenaCourseMap, [
    ['Torricelle lead rider', 140, 'pedalAngle'],
    ['Adige current', 11430, 'waterPhase'],
    ['arena finish scarf', 23970, 'scarfTip'],
  ]),
);

test('terraces, connected streets and the pink lane remain visible from the saddle', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(veronaArenaCourseMap, 140, { page, api, bluetooth, worldRide });
  // Use broad regions of the rider view rather than exact screenshot matches.
  for (const metres of [140, 6310, 11430, 16720, 21850, 23970]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const data = (await race.chasePreview()).toString('base64');
    const { plants, frontage, carpet } = await page.evaluate(async (jpeg) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(jpeg), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 240;
      canvas.height = 135;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 240, 135);
      image.close();
      const pixels = ctx.getImageData(0, 0, 240, 135).data;
      let plants = 0;
      let frontage = 0;
      let carpet = 0;
      for (let x = 0; x < 240; x++) {
        let wall = 0;
        for (let y = 24; y < 135; y++) {
          const i = 4 * (y * 240 + x);
          const r = pixels[i]!;
          const g = pixels[i + 1]!;
          const b = pixels[i + 2]!;
          if (g > b + 13 && g > r * 0.98 && g < 150) plants++;
          if (y < 62 && r > b + 24 && r > g + 9 && g > b + 5) wall++;
          if (y > 94 && x > 65 && x < 175 && r > g + 54 && b > g + 14) carpet++;
        }
        if (wall > 4) frontage++;
      }
      return { plants, frontage, carpet };
    }, data);
    if (metres < 10000)
      expect
        .soft(plants, `vine terraces and hillside planting at ${metres} m`)
        .toBeGreaterThan(550);
    else if (metres < 23000)
      expect.soft(frontage, `masonry above the horizon at ${metres} m`).toBeGreaterThan(72);
    else expect.soft(carpet, 'pink approach to the finish beneath the rider').toBeGreaterThan(1200);
  }
});
