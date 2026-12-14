// Utrecht (#2237). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { utrechtCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(utrechtCourseMap, [
    ['Utrecht cargo bicycle', 12320, 'cargoTravel'],
    ['Utrecht tour boat', 16780, 'boatTravel'],
    ['Nieuwegracht paddler', 16800, 'paddleAngle'],
  ]),
);

// Sample broad regions of a real chase frame. Keep clear of the rider's jersey.
async function landmarks(page: Page, frame: Buffer) {
  return page.evaluate(async (base64) => {
    const image = await createImageBitmap(
      new Blob([Uint8Array.from(atob(base64), (c) => c.charCodeAt(0))]),
    );
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 384;
    const ctx = canvas.getContext('2d')!;
    ctx.drawImage(image, 0, 0, 512, 384);
    image.close();
    const pixels = ctx.getImageData(0, 0, 512, 384).data;
    let scarlet = 0,
      canopy = 0,
      cobalt = 0,
      yellow = 0,
      green = 0,
      open = 0;
    for (let y = 20; y < 284; y++) {
      for (let x = 0; x < 512; x++) {
        const i = (512 * y + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        // At the centre of the vaulted passage, the exit frames daylit sky.
        if (x > 237 && x < 275 && y > 95 && y < 180 && b > 160 && b > r + 5) open++;
        if (y > 174 && x > 233 && x < 279) continue;
        if (x < 245 && y > 110 && y < 215 && r > 115 && r > g * 2 && r > b * 1.7) scarlet++;
        if (y < 180 && x > 184 && r > 194 && g > 193 && b > 179) canopy++;
        if (y > 114 && b > 116 && b > g * 1.35 && b > r * 1.7) cobalt++;
        if (y > 109 && r > 135 && g > 94 && g > 1.75 * b && r > g) yellow++;
        if (y < 158 && g > 54 && g > 1.08 * r && g > 1.28 * b) green++;
      }
    }
    return { scarlet, canopy, cobalt, yellow, green, open };
  }, frame.toString('base64'));
}

test.describe('Utrecht street views', () => {
  test.use({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });

  test('red wharf parasols, a shaded canal and blue-lit arches distinguish the three watersides', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(utrechtCourseMap, 140, { api, bluetooth, page, worldRide });
    const wharf = await landmarks(page, await race.chasePreview());
    await worldRide.startAt(16780);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(16780, 0);
    const bridge = await landmarks(page, await race.chasePreview());
    await worldRide.startAt(22320);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(22320, 0);
    const finish = await landmarks(page, await race.chasePreview());
    expect.soft(wharf.scarlet, 'red terrace umbrellas').toBeGreaterThan(240);
    expect.soft(bridge.green, 'lindens above the arch').toBeGreaterThan(2600);
    expect.soft(finish.cobalt, 'blue brick vaults and reflections').toBeGreaterThan(180);
  });

  test('the Dom frames the way out beneath the tower', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(utrechtCourseMap, 4500, { api, bluetooth, page, worldRide });
    const passage = await landmarks(page, await race.chasePreview());
    expect(passage.open, 'daylight through the Jacob van Eyckpassage').toBeGreaterThan(420);
  });

  test('the station roof and the signal crossing are distinct from the canal road', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(utrechtCourseMap, 8360, { api, bluetooth, page, worldRide });
    const station = await landmarks(page, await race.chasePreview());
    await worldRide.startAt(12320);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(12320, 0);
    const crossing = await landmarks(page, await race.chasePreview());
    expect.soft(station.canopy, 'white Stationsplein roof').toBeGreaterThan(2600);
    expect.soft(station.cobalt, 'garage signs').toBeGreaterThan(130);
    expect.soft(crossing.yellow, 'bus and pedestrian crossing').toBeGreaterThan(120);
    expect.soft(crossing.cobalt, 'cycle signs and rainbow crossing').toBeGreaterThan(75);
  });
});
