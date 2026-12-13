// Victoria Harbour (#2246). Each moving landmark follows the ride clock while it is in view.
import { victoriaHarbourCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(victoriaHarbourCourseMap, [
    ['Star Ferry', 1720, 'ferryTravel'],
    ['red-sailed junk', 5160, 'junkTravel'],
    ['container ship', 7180, 'freighterTravel'],
    ['Symphony beam', 9180, 'beamAngle'],
  ]),
);

test.describe('Victoria Harbour on a touch tablet', () => {
  test.use({
    viewport: { width: 1024, height: 768 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 1,
  });
  test('Victoria Harbour shows lamplight, harbour reflections and rooftop lasers', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(victoriaHarbourCourseMap, 0, {
      api,
      bluetooth,
      page,
      worldRide,
    });
    const sample = async (metres: number) => {
      await worldRide.startAt(metres);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
      const frame = await race.chasePreview();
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

        let warmth = 0,
          sky = 0;
        for (let y = 265; y < 305; y++) {
          for (let x = 480; x < 580; x++) {
            const i = 4 * (640 * y + x);
            warmth += pixels[i]! - pixels[i + 2]!;
          }
        }
        for (let y = 8; y < 28; y++)
          for (let x = 220; x < 420; x++) sky += pixels[4 * (640 * y + x)]!;
        // Look above the cyclist for floodlit sandstone and the amber arbour ribs.
        let masonry = 0,
          arbour = 0;
        for (let y = 25; y < 153; y++) {
          for (let x = 240; x < 640; x++) {
            const i = 4 * (640 * y + x);
            if (pixels[i]! > 168 && pixels[i]! - pixels[i + 2]! > 55) {
              if (x < 390) masonry++;
              if (x > 415) arbour++;
            }
          }
        }
        // Count scarlet light below the sail line, away from the rider's tail light.
        let reflected = 0;
        for (let y = 175; y < 225; y++) {
          for (let x = 130; x < 510; x++) {
            if (x > 295 && x < 345) continue;
            const i = 4 * (640 * y + x);
            if (
              pixels[i]! > 120 &&
              pixels[i]! > 1.8 * pixels[i + 1]! &&
              pixels[i]! > 1.8 * pixels[i + 2]!
            )
              reflected++;
          }
        }
        let rays = 0,
          rim = 0;
        for (let y = 0; y < 166; y++) {
          for (let x = 0; x < 640; x++) {
            const i = 4 * (640 * y + x);
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            if (y < 94 && g > 120 && g - r > 65 && g - b > 18) rays++;
            if (y > 120 && r > 165 && r - g > 80 && r - b > 36) rim++;
          }
        }
        return { warmth: warmth / 4000, sky: sky / 4000, masonry, arbour, reflected, rays, rim };
      }, frame.toString('base64'));
    };
    const lamp = await sample(17);
    const between = await sample(32);
    expect.soft(lamp.warmth - between.warmth, 'pool of lamplight').toBeGreaterThan(12);
    expect.soft((await sample(1720)).sky, 'night sky above the ferry').toBeLessThan(38);
    expect.soft((await sample(90)).masonry, 'floodlit clock tower').toBeGreaterThan(150);
    expect.soft((await sample(3380)).arbour, 'Avenue of Stars canopy').toBeGreaterThan(150);
    expect.soft((await sample(5160)).reflected, 'red light below the junk').toBeGreaterThan(70);
    const night = await sample(9180);
    expect.soft(night.rays, 'green laser fans above the roofs').toBeGreaterThan(70);
    expect.soft(night.rim, 'scarlet observation wheel').toBeGreaterThan(12);
  });
});

test('Victoria Harbour keeps offshore shipping within the Low draw budget', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(victoriaHarbourCourseMap, 0, { api, bluetooth, page, worldRide });
  for (const metres of [0, 90, 140, 7180]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls, 'draws at ' + metres).toBeLessThan(75);
  }
});
