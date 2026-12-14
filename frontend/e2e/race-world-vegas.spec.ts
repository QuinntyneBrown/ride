// Vegas (#2240). Each moving landmark follows the ride clock while it is in view.
import { vegasCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(vegasCourseMap, [
    ['Bellagio fountain jet', 3840, 'jetHeight'],
    ['Strip limousine', 1860, 'limoTravel'],
    ['High Roller pod', 8810, 'podHeight'],
  ]),
);

test('the northbound boulevard frames its landmarks against the night sky', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const race = await enterCourse(vegasCourseMap, 0, { api, bluetooth, page, worldRide });
  const viewAt = async (metres: number) => {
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
        const context = canvas.getContext('2d')!;
        context.drawImage(image, 0, 0, 640, 360);
        image.close();
        const pixels = context.getImageData(0, 0, 640, 360).data;
        let skyCap = 0,
          welcome = 0,
          track = 0,
          fountain = 0,
          balloon = 0,
          violet = 0,
          cyan = 0;
        for (let y = 0; y < 360; y++)
          for (let x = 0; x < 640; x++) {
            const i = (y * 640 + x) * 4;
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            // The old horizon mesh ended just below the top of the chase view.
            if (y < 36 && x > 215 && x < 425 && b > 53 && r > 34 && b > g + 8) skyCap++;
            if (y > 70 && y < 188 && x > 220 && x < 355 && r > 180 && r - g > 73 && r - b > 59)
              welcome++;
            if (y > 45 && y < 207 && x > 25 && x < 392 && r > 170 && r - g > 95 && r - b > 77)
              track++;
            if (x < 265 && y > 86 && y < 215 && r > 196 && g > 170 && b > 127 && r > b + 8)
              fountain++;
            if (x > 200 && y > 29 && y < 194 && b > 167 && b > r + 85 && b > g + 59) balloon++;
            if (
              x > 75 &&
              x < 486 &&
              y > 140 &&
              y < 276 &&
              r > 86 &&
              b > 162 &&
              b - g > 71 &&
              b - r > 38
            )
              violet++;
            if (
              x > 116 &&
              x < 527 &&
              y > 39 &&
              y < 275 &&
              b > 187 &&
              g > 165 &&
              b - r > 80 &&
              g - r > 48
            )
              cyan++;
          }
        return { skyCap, welcome, track, fountain, balloon, violet, cyan };
      },
      (await race.chasePreview()).toString('base64'),
    );
  };
  const start = await viewAt(140);
  expect.soft(start.skyCap, 'continuous sky above the median').toBeLessThan(570);
  expect.soft(start.welcome, 'red Welcome lettering and star').toBeGreaterThan(55);
  const ny = await viewAt(1860);
  expect.soft(ny.track, 'red coaster on the west side').toBeGreaterThan(85);
  const lake = await viewAt(3840);
  expect.soft(lake.fountain, 'fountains and lanterns west of the road').toBeGreaterThan(750);
  const paris = await viewAt(4780);
  expect.soft(paris.balloon, 'blue balloon visible below the tower').toBeGreaterThan(320);
  const canal = await viewAt(6330);
  expect.soft(canal.violet, 'lit pedestrian deck under the crowd').toBeGreaterThan(160);
  const finish = await viewAt(8810);
  expect.soft(finish.cyan, 'illuminated arches and wheel').toBeGreaterThan(135);
});
