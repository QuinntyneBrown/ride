// L2-2221. Each moving landmark follows the ride clock while it is in view.
import type { Page } from '@playwright/test';
import { strasbourgCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(strasbourgCourseMap, [
    ['Strasbourg vin chaud steam', 3570, 'steamRise'],
    ['Strasbourg tree lights', 7210, 'treeGlow'],
    ['Strasbourg canal reflection', 9870, 'canalRipple'],
  ]),
);

// Compare broad areas of the rendered chase view, away from the rider and
// HUD. Downsampling leaves room for antialiasing differences between GPUs.
async function coverage(page: Page, frame: Buffer) {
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

    const visible = {
      arch: 0,
      curtain: 0,
      paving: 0,
      cathedral: 0,
      ride: 0,
      chalet: 0,
      cane: 0,
      angel: 0,
      gifts: 0,
      bulbs: 0,
      red: 0,
      violet: 0,
      gold: 0,
    };
    for (let y = 5; y < 332; y++) {
      for (let x = 0; x < 512; x++) {
        if (Math.abs(x - 256) < 34 && y > 148) continue;
        const i = (y * 512 + x) * 4;
        const r = pixels[i]!,
          g = pixels[i + 1]!,
          b = pixels[i + 2]!;
        const white = r > 200 && g > 195 && b > 172;
        const warm = r > 183 && g > 119 && r > b + 47;
        const red = r > 142 && r > 1.9 * g && r > 1.6 * b;
        if (white && x > 90 && x < 422 && y < 162) visible.arch++;
        if (red && x > 158 && x < 354 && y < 173) visible.curtain++;
        if (warm && y > 245 && Math.abs(256 - x) < 150) visible.paving++;
        if (warm && x > 102 && x < 284 && y < 155) visible.cathedral++;
        if (warm && x > 300 && y < 203) visible.ride++;
        if (warm && x < 157 && y > 87 && y < 224) visible.chalet++;
        if (white && x > 143 && x < 369 && y < 165) visible.cane++;
        if (b > 168 && b > r + 44 && g > 107 && y < 172) visible.angel++;
        if (red && x < 181 && y < 184) visible.gifts++;
        if (white && x > 210 && x < 376 && y < 184) visible.bulbs++;
        if (red && x > 210 && x < 376 && y < 184) visible.red++;
        if (b > 118 && b > g + 37 && r > g + 10 && x < 216 && y > 90 && y < 225) visible.violet++;
        if (warm && x < 201 && y > 143 && y < 244) visible.gold++;
      }
    }
    return visible;
  }, frame.toString('base64'));
}

test.describe('Strasbourg chase views', () => {
  test.use({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });

  test('the arch opens onto scarlet light curtains and the cathedral square', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(strasbourgCourseMap, 120, { api, bluetooth, page, worldRide });
    const gate = await coverage(page, await race.chasePreview());
    await worldRide.startAt(1830);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(1830, 0);
    const square = await coverage(page, await race.chasePreview());
    expect.soft(gate.arch, 'white arch').toBeGreaterThan(620);
    expect.soft(gate.curtain, 'red curtains').toBeGreaterThan(50);
    expect.soft(gate.paving, 'lamplight on wet paving').toBeGreaterThan(40);
    expect.soft(square.cathedral, 'lit west front').toBeGreaterThan(245);
    expect.soft(square.ride, 'carousel on the right').toBeGreaterThan(524);
  });

  test('a copper counter and striped gate lead to the blue angels', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(strasbourgCourseMap, 3570, { api, bluetooth, page, worldRide });
    const market = await coverage(page, await race.chasePreview());
    await worldRide.startAt(5320);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(5320, 0);
    const lane = await coverage(page, await race.chasePreview());
    expect.soft(market.chalet, 'bright stall on the left').toBeGreaterThan(410);
    expect.soft(market.cane, 'striped arch').toBeGreaterThan(133);
    expect.soft(lane.angel, 'ice blue trumpeters').toBeGreaterThan(280);
    expect.soft(lane.gifts, 'red ribbons on projecting bays').toBeGreaterThan(74);
  });

  test('the tree and bridges light up the square and the river', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(strasbourgCourseMap, 7210, { api, bluetooth, page, worldRide });
    const tree = await coverage(page, await race.chasePreview());
    await worldRide.startAt(9870);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(9870, 0);
    const ill = await coverage(page, await race.chasePreview());
    expect.soft(tree.bulbs, 'tree bulbs and lanterns').toBeGreaterThan(175);
    expect.soft(tree.red, 'red ornaments').toBeGreaterThan(63);
    expect.soft(ill.violet, 'violet under the stone arches').toBeGreaterThan(55);
    expect.soft(ill.gold, 'lit embankment and reflections').toBeGreaterThan(90);
  });
});
