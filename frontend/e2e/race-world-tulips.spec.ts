// Tulips (#2236). Each moving landmark follows the ride clock while it is in view.
import { tulipsCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tulipsCourseMap, [
    ['Keukenhof sails', 4170, 'sailAngle'],
    ['Bollenstreek tulips', 5890, 'bloomSway'],
    ['Bollenstreek cyclist', 7640, 'cyclistTravel'],
  ]),
);

test('the bulb route keeps its flowers and landmarks in the chase view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(tulipsCourseMap, 0, { api, bluetooth, page, worldRide });
  const at = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    return page.evaluate(
      async (data) => {
        const photo = await createImageBitmap(
          new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
        );
        const canvas = document.createElement('canvas');
        canvas.width = 640;
        canvas.height = 360;
        const ctx = canvas.getContext('2d')!;
        ctx.drawImage(photo, 0, 0, 640, 360);
        photo.close();
        const pixels = ctx.getImageData(0, 0, 640, 360).data;
        let tulips = 0,
          bridge = 0,
          hyacinths = 0;
        for (let y = 94; y < 280; y++) {
          for (let x = 0; x < 640; x++) {
            const i = (y * 640 + x) * 4;
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            if (r > 164 && r - g > 82 && r - b > 46) tulips++;
            if (
              x > 176 &&
              x < 337 &&
              y > 132 &&
              y < 205 &&
              r > 124 &&
              g > 64 &&
              r - g > 31 &&
              g - b > 45
            )
              bridge++;
            if (x < 350 && b > 133 && b - g > 48 && b - r > 39) hyacinths++;
          }
        }
        return { tulips, bridge, hyacinths };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const opening = await at(140);
  expect.soft(opening.tulips, 'broad red tulip beds').toBeGreaterThan(1350);
  const water = await at(2160);
  expect.soft(water.bridge, 'ochre beam beside the canal').toBeGreaterThan(180);
  const bulbs = await at(5890);
  expect.soft(bulbs.hyacinths, 'blue and purple hyacinths').toBeGreaterThan(640);
});
