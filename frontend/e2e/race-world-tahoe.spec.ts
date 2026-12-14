// Lake Tahoe (#2225). Each moving landmark follows the ride clock while it is in view.
import { tahoeCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tahoeCourseMap, [
    ['Sand Harbor ripples', 3820, 'shoreRipple'],
    ['Zephyr Cove paddle', 7180, 'paddleAngle'],
    ['Tahoe City mooring', 15630, 'mooredHull'],
  ]),
);

test('Lake Tahoe keeps the skyline, coves and island visible from the bike', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(tahoeCourseMap, 120, { page, api, bluetooth, worldRide });
  for (const distance of [120, 3820, 7180, 11240, 15630, 19380]) {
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
      let seam = 0,
        turquoise = 0,
        red = 0,
        trees = 0,
        hulls = 0,
        forest = 0;
      for (let x = 10; x < 390; x++) {
        let skyEdge = false;
        for (let y = 0; y < 133; y++) {
          const i = 4 * (y * 400 + x),
            r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          // The old cylindrical panorama cut a pale-to-blue arc across the upper sky.
          const below = i + 3200;
          if (
            y < 50 &&
            b > 155 &&
            pixels[below + 2]! > 155 &&
            r - pixels[below]! > 53 &&
            b > r &&
            g > r
          )
            skyEdge = true;
          if (x < 175 && y > 65 && y < 125) {
            if (g > 148 && g - r > 64 && b > 156 && b - g < 32) turquoise++;
            if (r > 123 && r > 1.55 * g && r > 1.42 * b) red++;
            if (g > 1.1 * r && g > b && g < 135) trees++;
            if (y > 91 && Math.min(r, g, b) > 170 && Math.max(r, g, b) - Math.min(r, g, b) < 42)
              hulls++;
          }
          if (x > 260 && y > 28 && y < 104 && g > r && g > b && g < 138) forest++;
        }
        if (skyEdge) seam++;
      }
      return { seam, turquoise, red, trees, hulls, forest };
    }, view);
    if (distance === 120)
      expect.soft(scene.seam, 'abrupt edges between blue skies').toBeLessThan(22);
    if (distance === 3820)
      expect.soft(scene.turquoise, 'shallows around Bonsai Rock').toBeGreaterThan(250);
    if (distance === 7180) expect.soft(scene.red, 'sternwheel and red trim').toBeGreaterThan(40);
    if (distance === 11240)
      expect.soft(scene.trees, 'forested shores left of the rider').toBeGreaterThan(650);
    if (distance === 15630)
      expect.soft(scene.hulls, 'light hulls at the marina').toBeGreaterThan(38);
    if (distance === 19380)
      expect.soft(scene.forest, 'Jeffrey pine bank on the right').toBeGreaterThan(2500);
  }
});
