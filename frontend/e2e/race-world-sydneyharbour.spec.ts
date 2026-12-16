// L2-2224. Each moving landmark follows the ride clock while it is in view.
import { sydneyHarbourCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(sydneyHarbourCourseMap, [
    ['Sydney harbour ferry', 120, 'quayFerry'],
    ['Sydney midnight burst', 6770, 'burstRadius'],
    ['Sydney bridge cascade', 9230, 'cascadeFall'],
  ]),
);

test('Sydney Harbour keeps the rider and six landmarks visible after loading', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(sydneyHarbourCourseMap, 120, { page, api, bluetooth, worldRide });
  for (const distance of [120, 2360, 4580, 6770, 9230, 12130]) {
    await worldRide.startAt(distance);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(distance, 0);
    const view = (await race.chasePreview()).toString('base64');
    const scene = await page.evaluate(async (data) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 400;
      canvas.height = 225;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 400, 225);
      image.close();
      const pixels = ctx.getImageData(0, 0, 400, 225).data;
      let jersey = 0,
        lamps = 0,
        shell = 0,
        signals = 0,
        cascade = 0,
        wheel = 0;
      for (let x = 12; x < 388; x++) {
        for (let y = 15; y < 202; y++) {
          const i = 4 * (y * 400 + x),
            r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          const gold = r > 165 && g > 93 && b < g * 0.82;
          if (x > 184 && x < 216 && y > 98 && r > 90 && r > g * 1.55 && r > b * 1.5) jersey++;
          if (y < 126 && gold) lamps++;
          if (y < 105 && Math.min(r, g, b) > 146) shell++;
          if (y < 128 && g > 150 && g > 1.5 * r && g > b * 1.07) signals++;
          if (y > 74 && y < 152 && gold) cascade++;
          if (x < 177 && y < 114 && g > 139 && b > 130 && b > r * 1.28) wheel++;
        }
      }
      return { jersey, lamps, shell, signals, cascade, wheel };
    }, view);
    if (distance === 120) expect.soft(scene.lamps, 'wharf and ship lights').toBeGreaterThan(205);
    if (distance === 2360) expect.soft(scene.shell, 'illuminated shells').toBeGreaterThan(1550);
    if (distance === 4580) expect.soft(scene.jersey, 'rider on the approach').toBeGreaterThan(7);
    if (distance === 6770) expect.soft(scene.signals, 'green lane arrows').toBeGreaterThan(7);
    if (distance === 9230) expect.soft(scene.cascade, 'gold below the arch').toBeGreaterThan(230);
    if (distance === 12130)
      expect.soft(scene.wheel, 'blue wheel lights left of the gate').toBeGreaterThan(30);
  }
});
