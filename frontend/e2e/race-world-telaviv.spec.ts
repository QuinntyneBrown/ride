// Tel Aviv Promenade (#2228). Each moving landmark follows the ride clock while it is in view.
import { telAvivCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(telAvivCourseMap, [
    ['Frishman volleyball', 4250, 'beachBall'],
    ['Gordon marina hull', 2080, 'gordonRoll'],
    ['Banana Beach wave', 8360, 'swashTravel'],
  ]),
);

test('the promenade keeps its local landmarks legible in the chase view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  test.setTimeout(60_000);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(telAvivCourseMap, 0, { api, bluetooth, page, worldRide });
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
          tape: count(
            197,
            95,
            588,
            235,
            (r, g, b) => r > 171 && g > 106 && r - b > 104 && g - b > 52,
          ),
          blue: count(155, 135, 596, 253, (r, g, b) => b > 109 && b - r > 58 && b - g > 26),
          cafe: count(
            238,
            75,
            615,
            215,
            (r, g, b) => g > 88 && b > 105 && b - r > 56 && g - r > 52 && g > b + 8,
          ),
          lights: count(202, 52, 609, 185, (r, g, b) => r > 222 && g > 147 && r - b > 77),
          glints: count(342, 155, 630, 214, (r, g, b) => r > 212 && g > 145 && r - b > 35),
          foam: count(
            207,
            144,
            630,
            242,
            (r, g, b) => Math.min(r, g, b) > 179 && b > r - 20 && Math.abs(g - b) < 22,
          ),
          grass: count(6, 112, 259, 246, (r, g, b) => g > 71 && g - b > 32 && g > r + 4),
          town: count(323, 44, 590, 145, (r, g, b) => r > 131 && r - g > 18 && g - b > 32),
          fins: count(0, 58, 298, 190, (r, g, b) => r > 150 && r - g > 58 && r - b > 83),
          glass: count(0, 58, 298, 190, (r, g, b) => b > 124 && b - r > 55 && g - r > 34),
          pool: count(
            250,
            143,
            594,
            250,
            (r, g, b) => g > 136 && b > 152 && b - r > 74 && g - r > 66,
          ),
        };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const hotel = await at(120);
  expect.soft(hotel.fins, 'warm hotel balcony fins').toBeGreaterThan(140);
  expect.soft(hotel.glass, 'lagoon blue seafront glazing').toBeGreaterThan(200);
  expect
    .soft((await at(2080)).pool, 'aqua water visible beyond the timber deck')
    .toBeGreaterThan(360);
  const court = await at(4250);
  expect.soft(court.tape, 'yellow headband and posts of the net').toBeGreaterThan(175);
  expect.soft(court.blue, 'blue court boundaries').toBeGreaterThan(49);
  const cafe = await at(6470);
  expect.soft(cafe.cafe, 'turquoise terrace counter').toBeGreaterThan(245);
  expect.soft(cafe.lights, 'warm terrace lamps').toBeGreaterThan(31);
  const sea = await at(8360);
  expect.soft(sea.glints, 'sunlight on breaking water').toBeGreaterThan(155);
  expect.soft(sea.foam, 'lines of white wash').toBeGreaterThan(143);
  const jaffa = await at(10410);
  expect.soft(jaffa.grass, 'green bank of the southern promenade').toBeGreaterThan(1275);
  expect.soft(jaffa.town, 'sunlit sandstone above the port').toBeGreaterThan(820);
});
