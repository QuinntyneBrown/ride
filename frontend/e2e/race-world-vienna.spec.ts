// Vienna (#2247). Each moving landmark follows the ride clock while it is in view.
import { viennaRingCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(viennaRingCourseMap, [
    ['Vienna Ring tram', 140, 'tramTravel'],
    ['Athena fountain', 2020, 'jetHeight'],
    ['Stadtpark cyclist', 4710, 'pedalAngle'],
  ]),
);
test.describe('Vienna on a touch tablet', () => {
  test.use({
    viewport: { width: 1024, height: 768 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 1,
  });
  test('Vienna towers break the skyline and plane trees shade the road', async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(viennaRingCourseMap, 0, {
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

        // Count vertical edges in the sky above the roof line. The towers have
        // narrow windows and open stonework against the sky.
        let edges = 0;
        for (let y = 65; y < 120; y++) {
          for (let x = 276; x < 364; x++) {
            const i = 4 * (y * 640 + x);
            if (Math.abs(pixels[i]! - pixels[i + 8]!) > 28) edges++;
          }
        }
        let red = 0;
        for (let y = 268; y < 308; y++) {
          for (let x = 56; x < 136; x++) red += pixels[4 * (640 * y + x)]!;
        }
        // The city banners hang above the podium. The deckchairs sit at the edge
        // of the grass. Exclude the rider, whose jersey can be the same colour.
        function scarlet(top: number, bottom: number, left = 90, right = 550) {
          let count = 0;
          for (let y = top; y < bottom; y++) {
            for (let x = left; x < right; x++) {
              if (y > 178 && Math.abs(x - 320) < 48) continue;
              const i = 4 * (y * 640 + x);
              const r = pixels[i]!;
              if (r > 114 && r > 1.7 * Math.max(pixels[i + 1]!, pixels[i + 2]!)) count++;
            }
          }
          return count;
        }
        let gilding = 0;
        let parterre = 0;
        for (let y = 68; y < 188; y++) {
          for (let x = 175; x < 465; x++) {
            const i = 4 * (y * 640 + x);
            const r = pixels[i]!,
              g = pixels[i + 1]!,
              b = pixels[i + 2]!;
            if (r > 155 && g > 98 && b < 0.54 * g && r > 1.14 * g) gilding++;
            if (y >= 144 && g > 1.14 * r && g > 1.32 * b) parterre++;
          }
        }
        let stripes = 0;
        for (let y = 190; y < 265; y++) {
          for (let x = 70; x < 570; x++) {
            const i = 4 * (640 * y + x);
            if (Math.min(pixels[i]!, pixels[i + 1]!, pixels[i + 2]!) > 175) stripes++;
          }
        }
        return {
          stripes,
          flowers: scarlet(130, 198, 105, 254),
          gilding,
          parterre,
          edges,
          road: red / (40 * 80),
          banners: scarlet(95, 174),
          chairs: scarlet(174, 235),
        };
      }, frame.toString('base64'));
    };
    const beneath = await sample(22);
    const between = await sample(34);
    expect.soft((await sample(140)).stripes, 'crossing by the Opera').toBeGreaterThan(360);
    expect.soft((await sample(4710)).flowers, 'floral clock at Stadtpark').toBeGreaterThan(80);
    expect
      .soft(between.road - beneath.road, 'shade beneath the first avenue trees')
      .toBeGreaterThan(10);
    expect.soft((await sample(1190)).parterre, 'gardens between the museums').toBeGreaterThan(180);
    expect.soft((await sample(2020)).gilding, 'Athena against the portico').toBeGreaterThan(24);
    for (const [name, at] of [
      ['Rathaus', 2465],
      ['Votivkirche', 3035],
    ] as const) {
      const view = await sample(at);
      expect.soft(view.edges, name).toBeGreaterThan(100);
      if (name === 'Rathaus') {
        expect.soft(view.banners, 'Vienna city banners on the façade').toBeGreaterThan(45);
      } else {
        expect.soft(view.chairs, 'deckchairs in Sigmund-Freud-Park').toBeGreaterThan(20);
      }
    }
  });
});

test('Vienna tram and fountain stay within the Low draw budget and hold for reduced motion', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(viennaRingCourseMap, 0, { api, bluetooth, page, worldRide });
  for (const metres of [0, 140, 1900, 2020, 2465, 3035]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const calls = await worldRide.coursePose('drawCalls');
    expect(calls).toBeGreaterThan(0);
    expect.soft(calls, 'draws at ' + metres).toBeLessThan(100);
    const pose = () =>
      Promise.all(
        ['tramTravel', 'jetHeight', 'pedalAngle'].map((part) => worldRide.coursePose(part)),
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
