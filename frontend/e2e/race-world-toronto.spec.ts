// Toronto Waterfront Trail (#2232). Each moving landmark follows the ride clock while it is in view.
import { torontoCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(torontoCourseMap, [
    ['Queens Quay streetcar', 2630, 'streetcarPosition'],
    ['Toronto Island ferry', 9880, 'ferryCrossing'],
    ['Waterfront trail jogger', 140, 'runnerStride'],
    ['Jogger knee', 140, 'runnerKnee'],
    ['Maple fountain', 12810, 'jetHeight'],
  ]),
);

test('the waterfront route keeps its trail markings and landmarks visible in the chase view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  test.setTimeout(60_000);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(torontoCourseMap, 0, { api, bluetooth, page, worldRide });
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
        let blue = 0,
          green = 0,
          streetcar = 0,
          timber = 0,
          ferry = 0,
          shed = 0,
          yellow = 0,
          pink = 0,
          lake = 0;
        for (let y = 55; y < 337; y++) {
          for (let x = 0; x < 640; x++) {
            const i = (y * 640 + x) * 4;
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            // Lake blue and park green run the length of the red trail.
            if (
              x > 334 &&
              x < 575 &&
              y > 108 &&
              y < 249 &&
              r > 120 &&
              g > 50 &&
              r - g > 42 &&
              g - b > 25
            )
              timber++;
            if (
              x > 222 &&
              x < 444 &&
              y > 104 &&
              y < 192 &&
              Math.min(r, g, b) > 185 &&
              Math.max(r, g, b) - Math.min(r, g, b) < 26
            )
              ferry++;
            if (x > 51 && x < 309 && y > 73 && y < 189 && r > 124 && r - g > 80 && b < 74) shed++;
            if (x > 552 && x < 623 && y > 214 && y < 229 && r < 120 && b - r > 37) lake++;
            if (
              x > 227 &&
              x < 560 &&
              y > 95 &&
              y < 215 &&
              Math.min(r, g) > 148 &&
              r - b > 112 &&
              g - b > 60
            )
              yellow++;
            if (x > 238 && x < 590 && y > 81 && y < 202 && r > 190 && r - g > 49 && b - g > 14)
              pink++;
            if (y > 178 && x > 100 && x < 540) {
              if (b > 143 && b - r > 88 && g > 91 && g < 180) blue++;
              if (g > 138 && g - b > 82 && g - r > 9) green++;
            }
            if (x > 95 && x < 308 && y > 111 && y < 221 && r > 145 && r - g > 87 && g < 85)
              streetcar++;
          }
        }
        return { blue, green, streetcar, timber, ferry, shed, yellow, pink, lake };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  // A car can have left the platform by the time the first frame arrives.
  // Require a full-size passing streetcar within one service interval.
  await expect
    .poll(async () => (await at(2630)).streetcar, {
      message: 'scarlet tram on the reserved tracks',
      timeout: 18000,
      intervals: [1000],
    })
    .toBeGreaterThan(950);
  const trail = await at(140);
  expect.soft(trail.blue, 'lake-side paint').toBeGreaterThan(360);
  expect.soft(trail.green, 'city-side paint').toBeGreaterThan(360);
  const wave = await at(4910);
  expect.soft(wave.timber, 'raised warm timber ridges of the WaveDeck').toBeGreaterThan(560);
  const terminal = await at(9880);
  expect.soft(terminal.ferry, 'bright ferry superstructure in the harbour').toBeGreaterThan(1040);
  expect.soft(terminal.shed, 'red Pier 6 gable on the landing').toBeGreaterThan(330);
  expect.soft(terminal.lake, 'blue water continues up to the pier').toBeGreaterThan(180);
  const park = await at(7050);
  expect.soft(park.yellow, 'golden yellow shades at HTO Park').toBeGreaterThan(780);
  const beach = await at(12810);
  expect.soft(beach.pink, 'candy pink canopies at Sugar Beach').toBeGreaterThan(720);
});
