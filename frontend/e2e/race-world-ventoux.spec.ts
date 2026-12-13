// Mont Ventoux (#2244). Each moving landmark follows the ride clock while it is in view.
import { ventouxCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { test, expect } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(ventouxCourseMap, [
    ['Ventoux climber', 140, 'pedalAngle'],
    ['mistral flag', 4940, 'flagTip'],
    ['Ventoux summit supporter', 8220, 'armAngle'],
  ]),
);

test('the climb leaves cedar shade for the marked limestone traverse', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(ventouxCourseMap, 0, { api, bluetooth, page, worldRide });
  const sample = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    return page.evaluate(
      async (data) => {
        const image = await createImageBitmap(
          new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
        );
        const canvas = document.createElement('canvas');
        canvas.width = 640;
        canvas.height = 360;
        const ctx = canvas.getContext('2d')!;
        ctx.drawImage(image, 0, 0, 640, 360);
        image.close();
        const pixels = ctx.getImageData(0, 0, 640, 360).data;
        let shade = 0,
          yellow = 0;
        for (let y = 0; y < 360; y++)
          for (let x = 0; x < 640; x++) {
            const at = 4 * (640 * y + x);
            const r = pixels[at]!,
              g = pixels[at + 1]!,
              b = pixels[at + 2]!;
            if (y > 25 && y < 185 && x < 215 && g < 88) shade++;
            if (y > 110 && y < 285 && x < 264 && r > 151 && g > 108 && r - b > 85) yellow++;
          }
        return { shade, yellow };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const cedars = await sample(140);
  const traverse = await sample(4940);
  expect.soft(cedars.shade - traverse.shade, 'wooded roadside opens up').toBeGreaterThan(14000);
  expect.soft(traverse.yellow, 'snow poles above the drop').toBeGreaterThan(25);
});
