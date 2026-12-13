// Wicklow (#2247). Each moving landmark follows the ride clock while it is in view.
import { wicklowGapCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(wicklowGapCourseMap, [
    ['blackface sheep', 6240, 'grazingAngle'],
    ['gap tricolour', 10150, 'flagTip'],
    ['low cloud', 8680, 'cloudTravel'],
  ]),
);

test('Wicklow Gap keeps flowers distinct on the verge and the reservoir visible at the saddle', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(wicklowGapCourseMap, 0, { api, bluetooth, page, worldRide });
  for (const metres of [0, 140, 8680, 8704]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const frame = await race.chasePreview();
    const counts = await page.evaluate(async (data) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 480;
      canvas.height = 270;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 480, 270);
      image.close();
      const pixels = ctx.getImageData(0, 70, 480, 160).data;
      let purple = 0,
        gold = 0,
        water = 0;
      for (let i = 0; i < pixels.length; i += 4) {
        const x = (i / 4) % 480;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (x < 180 || x > 300) {
          if (r > g + 18 && b > g + 10 && r > 75) purple++;
          if (r > 135 && g > 100 && b < g * 0.62 && r > g) gold++;
        }
        if (x > 145 && x < 225 && b > r + 12 && g > r + 6 && b < 140) water++;
      }
      return { purple, gold, water };
    }, frame.toString('base64'));
    if (metres < 200) {
      expect.soft(counts.gold, 'gorse at ' + metres).toBeGreaterThan(90);
      expect.soft(counts.purple, 'heather at ' + metres).toBeGreaterThan(90);
    } else expect.soft(counts.water, 'reservoir at ' + metres).toBeGreaterThan(450);
  }
});

test('Wicklow Gap draws the flock within the Low budget and holds grazing in reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(wicklowGapCourseMap, 6240, { page, api, bluetooth, worldRide });
  const held = await worldRide.coursePose('grazingAngle');
  expect(held).not.toBeNull();
  for (const metres of [6220, 6240, 6256]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    expect(await worldRide.coursePose('grazingAngle')).toBe(held);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls, 'draw calls at ' + metres).toBeLessThan(80);
  }
});
