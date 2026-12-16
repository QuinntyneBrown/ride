// Westminster (#2247). Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { westminsterRushCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

async function inspectView(page: Page, frame: Buffer) {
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
    let amber = 0,
      top = 360,
      bottom = 0,
      leftCanopy = 0,
      canopy = 0,
      twilight = 0,
      upperDeck = 0;
    for (let y = 0; y < 360; y++)
      for (let x = 0; x < 640; x++) {
        const i = 4 * (640 * y + x);
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        if (y > 265 && y < 315 && x > 100 && x < 220) amber += r - b;
        if (y < 65 && b > r + 15 && b > g + 5) twilight++;
        // The upper rear window of the stationary double-decker at 8 m.
        if (x > 150 && x < 204 && y > 94 && y < 115 && r > 185 && g > 120 && b < g - 29)
          upperDeck++;
        // Above the pavements, excluding lawn, rider and road markings.
        if (y < 150 && (x < 210 || x > 430) && g > r + 6 && g > b + 8) {
          canopy++;
          if (x < 210) leftCanopy++;
        }
        // The dusk sky is also blue. Count only bright indigo lights.
        if (x > 195 && x < 445 && b > r + 28 && b > g + 20 && b > 170) {
          top = Math.min(top, y);
          bottom = Math.max(bottom, y);
        }
      }
    return { amber: amber / (119 * 49), top, bottom, canopy, leftCanopy, twilight, upperDeck };
  }, frame.toString('base64'));
}

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(westminsterRushCourseMap, [
    ['red double-decker', 140, 'busTravel'],
    ['black London cab', 2380, 'cabTravel'],
    ['London Eye', 4620, 'wheelAngle'],
  ]),
);

test('Westminster traffic stays within the Low draw budget and holds for reduced motion', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const race = await enterCourse(westminsterRushCourseMap, 8, { api, bluetooth, page, worldRide });
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(8, 0);
  const bus = await inspectView(page, await race.chasePreview());
  expect.soft(bus.upperDeck, 'upper deck lights behind the rider-facing glass').toBeGreaterThan(60);
  for (const metres of [0, 140, 430, 2380, 4440, 4620]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls, 'draws at ' + metres).toBeLessThan(100);
    const pose = () =>
      Promise.all(
        ['busTravel', 'cabTravel', 'wheelAngle'].map((part) => worldRide.coursePose(part)),
      );
    const stopped = await pose();
    expect(stopped).not.toContain(null);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
    );
    expect(await pose()).toEqual(stopped);
  }
});

test.describe('Westminster on a touch tablet', () => {
  test.use({
    viewport: { width: 1024, height: 768 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 1,
  });
  test('Westminster lamps, tree-lined streets and the illuminated Eye stay visible from the bike', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(westminsterRushCourseMap, 0, {
      api,
      bluetooth,
      page,
      worldRide,
    });
    const sample = async (metres: number) => {
      await worldRide.startAt(metres);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
      const frame = await race.chasePreview();
      return inspectView(page, frame);
    };
    const lit = await sample(32);
    const dark = await sample(48);
    expect.soft(lit.amber - dark.amber, 'warm light beneath bridge lamps').toBeGreaterThan(8);
    for (const metres of [665, 920, 1220, 2380]) {
      const street = await sample(metres);
      if (metres <= 920)
        expect.soft(street.leftCanopy, 'the square approach at ' + metres).toBeGreaterThan(600);
      expect
        .soft(street.canopy, 'plane trees above the pavement at ' + metres)
        .toBeGreaterThan(600);
    }
    const bridge = await sample(315);
    expect.soft(bridge.twilight, 'blue sky around the gilded tower').toBeGreaterThan(2200);
    const eye = await sample(4340);
    expect.soft(eye.bottom - eye.top, 'extent of the illuminated rim').toBeGreaterThan(75);
    const bar = (await race.bar.boundingBox())!;
    expect((eye.top * 768) / 360).toBeGreaterThan(bar.y + bar.height + 12);
  });
});
