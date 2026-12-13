// Yosemite (#2252). Each moving landmark follows the ride clock while it is in view.
import { yosemiteValleyCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(yosemiteValleyCourseMap, [
    ['park shuttle', 140, 'shuttleTravel'],
    ['Bridalveil ribbon', 4820, 'veilBend'],
    ['Yosemite Falls', 9640, 'waterTravel'],
  ]),
);

test('the forest separates the meadow from the granite at all three overlooks', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(yosemiteValleyCourseMap, 2900, {
    page,
    api,
    bluetooth,
    worldRide,
  });
  for (const metres of [2900, 9640, 12740]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const frame = await race.chasePreview();
    // Count the horizontal extent of shaded foliage, allowing gaps for the
    // falls, open meadow and rider. Individual trees can move within the view.
    const fraction = await page.evaluate(async (data) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 240;
      canvas.height = 135;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 240, 135);
      image.close();
      const pixels = ctx.getImageData(0, 40, 240, 42).data;
      let forest = 0;
      for (let x = 0; x < 240; x++) {
        let needles = 0;
        for (let i = x * 4; i < pixels.length; i += 240 * 4) {
          const r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          if (g < 140 && g > r * 0.95 && g > b + 10) needles++;
        }
        if (needles >= 3) forest++;
      }
      return forest / 240;
    }, frame.toString('base64'));
    expect.soft(fraction, 'tree cover at ' + metres + ' m').toBeGreaterThan(0.5);
  }
});
