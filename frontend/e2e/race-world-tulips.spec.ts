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
    ['City bike pedals', 7640, 'bulbPedalAngle'],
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
          hyacinths = 0,
          drawbridge = 0,
          brick = 0,
          sails = 0;
        for (let y = 45; y < 280; y++) {
          for (let x = 0; x < 640; x++) {
            const i = (y * 640 + x) * 4;
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            if (
              x > 181 &&
              x < 435 &&
              y > 87 &&
              y < 152 &&
              r > 59 &&
              r - g > 28 &&
              r - b > 31 &&
              g < 83
            )
              brick++;
            // The bridge posts read as warm grey where the timber is in shadow.
            if (
              y > 162 &&
              y < 211 &&
              x > 343 &&
              x < 489 &&
              r > 108 &&
              g > 100 &&
              b > 89 &&
              r >= b &&
              r - b < 28 &&
              Math.abs(r - g) < 12
            )
              drawbridge++;
            if (y < 121 && x > 229 && x < 423 && r < 123 && g < 122 && b < 120) sails++;
            if (y < 94) continue;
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
        return { tulips, bridge, hyacinths, drawbridge, sails, brick };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const opening = await at(140);
  expect.soft(opening.tulips, 'broad red tulip beds').toBeGreaterThan(1350);
  const water = await at(2160);
  expect.soft(water.bridge, 'ochre beam beside the canal').toBeGreaterThan(180);
  const garden = await at(4170);
  expect.soft(garden.drawbridge, 'white timber bridge at Keukenhof').toBeGreaterThan(700);
  const bulbs = await at(5890);
  expect.soft(bulbs.hyacinths, 'blue and purple hyacinths').toBeGreaterThan(640);
  const farm = await at(7640);
  expect.soft(farm.brick, 'brick farmhouse and bulb drying shed').toBeGreaterThan(1070);
  const sprint = await at(9920);
  expect.soft(sprint.sails, 'dark sail lattice against the sky').toBeGreaterThan(140);
});
