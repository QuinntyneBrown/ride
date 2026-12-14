// Times Square (#2231). Each moving landmark follows the ride clock while it is in view.
import { timessquareCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(timessquareCourseMap, [
    ['Times Square countdown', 7220, 'countdownNumeral'],
    ['Broadway confetti', 8520, 'confettiHeight'],
    ['Duffy Square crowd breath', 5190, 'breathRadius'],
  ]),
);

test('theatre crossing, red steps and final crossing stay visible from the bike', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(timessquareCourseMap, 120, { page, api, bluetooth, worldRide });
  for (const distance of [120, 3380, 8646]) {
    await worldRide.startAt(distance);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(distance, 0);
    const view = (await race.chasePreview()).toString('base64');
    const { green, steps, crossing } = await page.evaluate(async (data) => {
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
      let green = 0,
        steps = 0,
        crossing = 0;
      // Sample the two green overhead signs, the red stair wedge and the
      // white crossing in their own windows at the three camera positions.
      for (let y = 87; y < 112; y++) {
        for (let x = 74; x < 327; x++) {
          if (x > 182 && x < 218 && y > 101) continue;
          const i = 4 * (y * 400 + x);
          const r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          if (x > 148 && x < 251 && y > 88 && y < 105 && g > 102 && g > 1.3 * r && g > 1.1 * b)
            green++;
          if (x > 178 && x < 260 && r > 175 && r > 1.75 * g && r > 1.75 * b) steps++;
          if (
            y > 93 &&
            y < 104 &&
            Math.min(r, g, b) > 148 &&
            Math.max(r, g, b) - Math.min(r, g, b) < 40
          )
            crossing++;
        }
      }
      return { green, steps, crossing };
    }, view);
    if (distance === 120) expect.soft(green, 'Broadway street blades').toBeGreaterThan(75);
    if (distance === 3380) expect.soft(steps, 'lit TKTS risers').toBeGreaterThan(300);
    if (distance === 8646)
      expect.soft(crossing, 'road visible through the final block').toBeGreaterThan(250);
  }
});
