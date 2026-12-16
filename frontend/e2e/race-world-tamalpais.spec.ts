// Mount Tamalpais (#2226). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { tamalpaisCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(tamalpaisCourseMap, [
    ['Marin club cyclist', 2310, 'clubCrank'],
    ['Marin inversion', 4770, 'fogDrift'],
    ['Stinson breaker', 9420, 'surfTravel'],
  ]),
);

// Measure the visible chase frame at one resolution on every tablet.
async function colours(page: Page, frame: Buffer) {
  return page.evaluate(async (data) => {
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
    let ferns = 0,
      sign = 0,
      crown = 0,
      fog = 0,
      water = 0,
      car = 0,
      roof = 0;
    const towers = new Uint16Array(310);
    for (let y = 40; y < 260; y++) {
      for (let x = 0; x < 640; x++) {
        const i = (640 * y + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 140 && (x < 170 || x > 470) && g > r + 10 && g > b + 17) ferns++;
        if (x > 340 && y < 196 && g > r + 31 && b > r + 19 && g > b + 4) sign++;
        if (x < 269 && y < 185 && g < 117 && g > r + 6 && g > b + 9) crown++;
        if (x < 237 && y > 122 && y < 215 && r > 164 && g > 170 && b > 176) fog++;
        if (x > 18 && x < 310 && y > 63 && y < 181 && r > 102 && r > g + 35 && r > b + 30)
          towers[x] = towers[x]! + 1;
        if (x < 258 && y > 142 && y < 224 && b > r + 44 && g > r + 42 && b < g + 15) water++;
        if (
          x > 65 &&
          x < 278 &&
          y > 108 &&
          y < 208 &&
          r > 85 &&
          g < 66 &&
          b < 64 &&
          r > g + 42 &&
          r > b + 34
        )
          car++;
        if (
          x > 332 &&
          x < 505 &&
          y < 146 &&
          r > 108 &&
          g < 108 &&
          b < 83 &&
          r > g + 42 &&
          r > b + 48
        )
          roof++;
      }
    }
    // Long vertical runs on both sides of the span, away from the jersey.
    const first = towers.findIndex((n) => n > 17);
    let span = 0;
    if (first >= 0) {
      for (let i = first; i < towers.length; i++) {
        if (towers[i]! > 17) span = i - first;
      }
    }
    return { ferns, sign, crown, fog, span, water, car, roof };
  }, frame.toString('base64'));
}

test('Mount Tamalpais climbs from green redwood banks past Four Corners to an oak over fog', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(tamalpaisCourseMap, 120, { api, bluetooth, page, worldRide });
  const grove = await colours(page, await race.chasePreview());
  expect.soft(grove.ferns, 'greenery on the banks beside the rider').toBeGreaterThan(1350);
  await worldRide.startAt(2310);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(2310, 0);
  const junction = await colours(page, await race.chasePreview());
  expect.soft(junction.sign, 'green guide above the riders on the right').toBeGreaterThan(115);
  await worldRide.startAt(4770);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4770, 0);
  const ridge = await colours(page, await race.chasePreview());
  expect.soft(ridge.crown, 'oak foliage to the left').toBeGreaterThan(520);
  expect.soft(ridge.fog, 'fog visible below the crest').toBeGreaterThan(730);
});

test('Mount Tamalpais frames both towers, the Stinson shallows and the East Peak railway', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(tamalpaisCourseMap, 6950, { api, bluetooth, page, worldRide });
  const bridge = await colours(page, await race.chasePreview());
  expect.soft(bridge.span, 'two separate vermilion towers above the fog').toBeGreaterThan(73);
  await worldRide.startAt(9420);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(9420, 0);
  const coast = await colours(page, await race.chasePreview());
  expect.soft(coast.water, 'blue-green water off the beach').toBeGreaterThan(580);
  await worldRide.startAt(11920);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(11920, 0);
  const peak = await colours(page, await race.chasePreview());
  expect.soft(peak.car, 'maroon gravity car on the left').toBeGreaterThan(70);
  expect.soft(peak.roof, 'warm lookout roof above the right bank').toBeGreaterThan(66);
});
