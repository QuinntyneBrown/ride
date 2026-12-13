// Winterlude (#2251). Each moving landmark follows the ride clock while it is in view.
import { winterludeOttawaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(winterludeOttawaCourseMap, [
    ['canal skater', 140, 'skateAngle'],
    ['festival pennant', 4120, 'flagTip'],
    ['ice gallery lights', 11340, 'lightLevel'],
  ]),
);

test('Winterlude skaters stay within the Low draw budget', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(winterludeOttawaCourseMap, 140, { api, bluetooth, page, worldRide });
  for (const metres of [140, 2292, 4120]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls).toBeLessThan(100);
  }
});

test('Pretoria Bridge casts shade across the ice', async ({ api, bluetooth, page, worldRide }) => {
  const race = await enterCourse(winterludeOttawaCourseMap, 2292, {
    api,
    bluetooth,
    page,
    worldRide,
  });
  const ice = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const frame = await race.chasePreview();
    return page.evaluate(async (data) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 240, 135);
      image.close();
      const pixels = ctx.getImageData(30, 94, 42, 18).data;
      let total = 0;
      for (let i = 0; i < pixels.length; i += 4)
        total += 0.2126 * pixels[i]! + 0.7152 * pixels[i + 1]! + 0.0722 * pixels[i + 2]!;
      return total / (42 * 18);
    }, frame.toString('base64'));
  };
  expect(await ice(2292)).toBeLessThan(0.8 * (await ice(2350)));
});
