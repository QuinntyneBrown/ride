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
          boards: count(2, 117, 635, 258, (r, g, b) => b > 135 && b - r > 79 && b - g > 42),
          foam: count(
            80,
            104,
            600,
            237,
            (r, g, b) => Math.min(r, g, b) > 194 && b > r - 20 && Math.abs(g - b) < 28,
          ),
          ocean: count(
            12,
            114,
            631,
            231,
            (r, g, b) => b > 145 && g > 148 && g - r > 67 && b - r > 64,
          ),
          paving: count(0, 137, 635, 296, (r, g, b) => b > 133 && b - r > 70 && b - g > 32),
          gold: count(0, 137, 635, 296, (r, g, b) => r > 201 && r - g > 19 && g - b > 61),
          tower34: count(
            75,
            53,
            586,
            234,
            (r, g, b) => r > 193 && g > 131 && g - b > 76 && r - b > 113,
          ),
          rescue: count(20, 67, 604, 252, (r, g, b) => r > 150 && r - g > 81 && r - b > 78),
          roof: count(0, 54, 496, 218, (r, g, b) => r > 182 && r - g > 86 && g - b > 24),
          tram: count(
            34,
            82,
            586,
            264,
            (r, g, b) => r > 180 && g > 135 && g - b > 78 && r - b > 112,
          ),
          cab: count(67, 76, 515, 246, (r, g, b) => r < 42 && b > 49 && b - r > 24 && b - g > 8),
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
  const surf = await at(4420);
  expect.soft(surf.boards, 'bright blue training boards on the sand').toBeGreaterThan(245);
  expect.soft(surf.foam, 'white foam breaking across the Pacific').toBeGreaterThan(285);
  expect.soft(surf.ocean, 'turquoise water behind the shallows').toBeGreaterThan(1200);
  const plaza = await at(6630);
  expect.soft(plaza.paving, 'blue paving beneath the Cavill arch').toBeGreaterThan(440);
  expect.soft(plaza.gold, 'gold wave painted across the plaza').toBeGreaterThan(247);
  const patrol = await at(9050);
  expect.soft(patrol.tower34, 'yellow lifeguard cabin and rescue board').toBeGreaterThan(687);
  expect.soft(patrol.rescue, 'red flags and rescue buggy at Tower 34').toBeGreaterThan(212);
  const rail = await at(12880);
  expect.soft(rail.roof, 'orange platform canopy').toBeGreaterThan(323);
  expect.soft(rail.tram, 'yellow body of the passing tram').toBeGreaterThan(1680);
  expect.soft(rail.cab, 'dark blue cab glass and lower trim').toBeGreaterThan(708);
});
