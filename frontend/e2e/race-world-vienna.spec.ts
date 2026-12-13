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
  test('Vienna towers break the skyline between the panels', async ({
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
        return edges;
      }, frame.toString('base64'));
    };
    for (const [name, at] of [
      ['Rathaus', 2465],
      ['Votivkirche', 3035],
    ] as const) {
      expect.soft(await sample(at), name).toBeGreaterThan(100);
    }
  });
});
