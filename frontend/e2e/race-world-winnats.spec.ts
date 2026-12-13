// Winnats Pass (#2250). Each moving landmark follows the ride clock while it is in view.
import { winnatsPassCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(winnatsPassCourseMap, [
    ['gorge sheep', 6380, 'grazingAngle'],
    ['climbing cyclist', 7060, 'pedalAngle'],
    ['moorland walker', 9860, 'strideAngle'],
  ]),
);

test('Winnats Pass shows a continuous valley and a shaded lane in the narrows', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(winnatsPassCourseMap, 0, { page, api, bluetooth, worldRide });
  const sample = async (metres: number) => {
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
      const pixels = ctx.getImageData(0, 0, 240, 135).data;
      let gap = 0,
        widest = 0,
        total = 0;
      for (let x = 0; x < 240; x++) {
        let landscape = false;
        for (let y = 20; y < 54; y++) {
          const i = (240 * y + x) * 4;
          if (pixels[i + 1]! < 155 && pixels[i + 2]! < 145) landscape = true;
        }
        gap = landscape ? 0 : gap + 1;
        widest = Math.max(widest, gap);
      }
      for (let y = 102; y < 120; y++)
        for (let x = 134; x < 160; x++) total += pixels[(240 * y + x) * 4 + 1]!;
      return { widest, road: total / (26 * 18) };
    }, frame.toString('base64'));
  };
  const approach = await sample(0);
  expect.soft(approach.widest).toBeLessThan(24);
  expect((await sample(6380)).road).toBeLessThan(approach.road * 0.85);
});
