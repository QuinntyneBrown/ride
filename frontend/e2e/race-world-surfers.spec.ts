// L2-2223. Each moving landmark follows the ride clock while it is in view.
import { surfersCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(surfersCourseMap, [
    ['Gold Coast breaker', 4420, 'breakerTravel'],
    ['Gold Coast patrol flag', 9050, 'patrolFold'],
    ['Gold Coast tram', 12880, 'tramTravel'],
  ]),
);

test('the Esplanade keeps local landmarks visible in the chase view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  test.setTimeout(60_000);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(surfersCourseMap, 0, { api, bluetooth, page, worldRide });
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
        const count = (
          x0: number,
          y0: number,
          x1: number,
          y1: number,
          match: (r: number, g: number, b: number) => boolean,
        ) => {
          let result = 0;
          for (let y = y0; y < y1; y++)
            for (let x = x0; x < x1; x++) {
              const i = 4 * (y * 640 + x);
              if (match(pixels[i]!, pixels[i + 1]!, pixels[i + 2]!)) result++;
            }
          return result;
        };
        return {
          banner: count(0, 16, 292, 200, (r, g, b) => r > 167 && r - g > 72 && r - b > 79),
          shop: count(0, 110, 231, 240, (r, g, b) => b > 66 && b - r > 31 && g - r > 18 && r < 53),
          tower: count(
            174,
            36,
            366,
            168,
            (r, g, b) => b > 111 && b - r > 43 && g - r > 35 && b - g < 32,
          ),
        };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const street = await at(120);
  expect.soft(street.banner, 'warm banner fabric above shopfronts').toBeGreaterThan(81);
  expect.soft(street.shop, 'blue shaded windows along the podium').toBeGreaterThan(297);
  expect.soft((await at(2230)).tower, 'turquoise Q1 rises above low shops').toBeGreaterThan(493);
});
