// Trollstigen (#2235). Each moving landmark follows the ride clock while it is in view.
import { trollstigenCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(trollstigenCourseMap, [
    ['Trollstigen camper', 7280, 'camperTravel'],
    ['Stigfossen waterfall', 4980, 'waterPhase'],
    ['Trollstigen summit cloud', 9450, 'cloudTravel'],
  ]),
);

test('valley lodge, road edges, torrent and lookout are visible from the bike', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(trollstigenCourseMap, 140, { page, api, bluetooth, worldRide });
  for (const distance of [140, 2450, 4980, 11780]) {
    await worldRide.startAt(distance);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(distance, 0);
    const view = (await race.chasePreview()).toString('base64');
    const { timber, stripes, water, steel } = await page.evaluate(async (data) => {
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
      let timber = 0,
        stripes = 0,
        water = 0,
        steel = 0;
      // Omit sky, jersey and the edge of the frame. Isolate neutral white on the wet road.
      for (let y = 52; y < 212; y++) {
        for (let x = 12; x < 388; x++) {
          if (x > 172 && x < 228 && y > 106) continue;
          const i = 4 * (y * 400 + x);
          const r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          if (y < 158 && r > 76 && r > 1.29 * g && g > 1.12 * b) timber++;
          if (y > 142 && Math.min(r, g, b) > 153 && Math.max(r, g, b) - Math.min(r, g, b) < 28)
            stripes++;
          if (y > 69 && y < 146 && r > 172 && g > 177 && b > 177) water++;
          if (y > 72 && y < 164 && r > 94 && r > 1.58 * g && r > 1.9 * b) steel++;
        }
      }
      return { timber, stripes, water, steel };
    }, view);
    if (distance === 140) expect.soft(timber, 'timber gables').toBeGreaterThan(600);
    if (distance === 2450) expect.soft(stripes, 'pale shoulder lines').toBeGreaterThan(42);
    if (distance === 4980) expect.soft(water, 'Stigfossen white water').toBeGreaterThan(460);
    if (distance === 11780)
      expect.soft(steel, 'folded rust-coloured parapets').toBeGreaterThan(145);
  }
});
