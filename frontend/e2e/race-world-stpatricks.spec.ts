// L2-2219. Each moving landmark follows the ride clock while it is in view.
import { stpatricksCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(stpatricksCourseMap, [
    ['Dublin pipe band', 6580, 'drumStroke'],
    ['Dublin parade puppet', 8710, 'puppetNod'],
    ['Dublin tricolour', 120, 'flagWave'],
  ]),
);

test('the Dublin parade keeps local landmarks visible in the chase view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  test.setTimeout(60_000);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(stpatricksCourseMap, 0, { api, bluetooth, page, worldRide });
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
          stone: count(
            95,
            45,
            556,
            181,
            (r, g, b) => r > 185 && g > 165 && r - b > 13 && r - b < 59,
          ),
          roof: count(211, 2, 422, 108, (r, g, b) => r > 176 && r - g > 54 && r - b > 84),
          tartan: count(
            34,
            140,
            610,
            277,
            (r, g, b) => b > 105 && b - r > 47 && g - r > 16 && b - g > 14,
          ),
          drum: count(
            81,
            104,
            596,
            256,
            (r, g, b) => r > 154 && r - g > 68 && r - b > 62 && g < 91,
          ),
          scales: count(133, 53, 517, 218, (r, g, b) => g > 117 && g - r > 52 && b - r > 25),
          fins: count(90, 43, 555, 228, (r, g, b) => r > 170 && r - g > 61 && r - b > 88),
          water: count(
            45,
            126,
            590,
            296,
            (r, g, b) => b > 99 && b - r > 28 && g - r > 18 && b - g < 39,
          ),
          launch: count(
            76,
            109,
            590,
            253,
            (r, g, b) => r > 151 && r - g > 69 && r - b > 62 && g < 97,
          ),
          shamrock: count(6, 40, 284, 199, (r, g, b) => g > 121 && g - r > 51 && g - b > 36),
          tricolour: count(380, 40, 639, 209, (r, g, b) => r > 178 && r - g > 50 && r - b > 85),
          steel: count(
            283,
            2,
            357,
            129,
            (r, g, b) => r > 202 && g > 204 && b > 211 && Math.abs(r - b) < 33,
          ),
        };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };

  const street = await at(120);
  expect.soft(street.shamrock, 'shamrock fabric on the left').toBeGreaterThan(390);
  expect.soft(street.tricolour, 'orange fly edges on the right').toBeGreaterThan(127);
  expect.soft((await at(2180)).steel, 'sunlit Spire above roof level').toBeGreaterThan(555);
  const gpo = await at(4290);
  expect.soft(gpo.stone, 'light limestone of the GPO').toBeGreaterThan(3440);
  expect.soft(gpo.roof, 'tricolour above the portico').toBeGreaterThan(109);
  const band = await at(6580);
  expect.soft(band.tartan, 'blue tartan below the tunics').toBeGreaterThan(251);
  expect.soft(band.drum, 'scarlet drum shells and sash').toBeGreaterThan(152);
  const puppet = await at(8710);
  expect.soft(puppet.scales, 'green scales above the cart').toBeGreaterThan(1268);
  expect.soft(puppet.fins, 'coral fins and gold trim').toBeGreaterThan(933);
  const river = await at(11790);
  expect.soft(river.water, 'open river below the footbridge').toBeGreaterThan(4163);
  expect.soft(river.launch, 'red launch upstream').toBeGreaterThan(119);
});
