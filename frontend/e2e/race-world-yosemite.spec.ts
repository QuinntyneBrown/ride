// Yosemite (#2252). Each moving landmark follows the ride clock while it is in view.
import { yosemiteValleyCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(yosemiteValleyCourseMap, [
    ['park shuttle', 140, 'shuttleTravel'],
    ['shuttle wheels', 140, 'wheelTurn'],
    ['birds over the meadow', 2900, 'bankAngle'],
    ['sunlight through the grove', 140, 'groveLight'],
    ['Merced current', 6910, 'riverDrift'],
    ['Bridalveil ribbon', 4820, 'veilBend'],
    ['Yosemite Falls', 9640, 'waterTravel'],
  ]),
);

test('the forest separates the meadow from the granite at all three overlooks', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(yosemiteValleyCourseMap, 2900, {
    page,
    api,
    bluetooth,
    worldRide,
  });
  for (const metres of [2900, 9640, 12740]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const frame = await race.chasePreview();
    // Count the horizontal extent of shaded foliage, allowing gaps for the
    // falls, open meadow and rider. Individual trees can move within the view.
    const fraction = await page.evaluate(async (data) => {
      const image = await createImageBitmap(
        new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
      );
      const canvas = document.createElement('canvas');
      canvas.width = 240;
      canvas.height = 135;
      const ctx = canvas.getContext('2d')!;
      ctx.drawImage(image, 0, 0, 240, 135);
      image.close();
      const pixels = ctx.getImageData(0, 40, 240, 42).data;
      let forest = 0;
      for (let x = 0; x < 240; x++) {
        let needles = 0;
        for (let i = x * 4; i < pixels.length; i += 240 * 4) {
          const r = pixels[i]!,
            g = pixels[i + 1]!,
            b = pixels[i + 2]!;
          if (g < 140 && g > r * 0.95 && g > b + 10) needles++;
        }
        if (needles >= 3) forest++;
      }
      return forest / 240;
    }, frame.toString('base64'));
    expect.soft(fraction, 'tree cover at ' + metres + ' m').toBeGreaterThan(0.5);
  }
});

// Sample broad colour ranges in the rider's view. No screenshot baseline or exact pixel positions.
test('valley light and landmarks stay visible from the bicycle', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const race = await enterCourse(yosemiteValleyCourseMap, 12740, {
    page,
    api,
    bluetooth,
    worldRide,
  });
  const view = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const frame = await race.chasePreview();
    const pixels = Buffer.from(
      await page.evaluate(async (data) => {
        const bitmap = await createImageBitmap(
          new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))]),
        );
        const canvas = document.createElement('canvas');
        canvas.width = 480;
        canvas.height = 270;
        const ctx = canvas.getContext('2d')!;
        ctx.drawImage(bitmap, 0, 0, 480, 270);
        bitmap.close();
        const bytes = ctx.getImageData(0, 0, 480, 270).data;
        let encoded = '';
        for (let i = 0; i < bytes.length; i += 8192)
          encoded += String.fromCharCode(...bytes.subarray(i, i + 8192));
        return btoa(encoded);
      }, frame.toString('base64')),
      'base64',
    );
    return (
      top: number,
      bottom: number,
      matches: (r: number, g: number, b: number) => boolean,
      left = 0,
      right = 480,
    ) => {
      let n = 0;
      for (let i = 4 * 480 * top; i < 4 * 480 * bottom; i += 4)
        if (
          (i / 4) % 480 >= left &&
          (i / 4) % 480 < right &&
          matches(pixels[i]!, pixels[i + 1]!, pixels[i + 2]!)
        )
          n++;
      return n;
    };
  };
  const dome = await view(12740);
  expect
    .soft(
      dome(0, 73, (r, g, b) => b > r + 55 && g > r + 24 && b > 145),
      'clear blue above the ridge',
    )
    .toBeGreaterThan(2200);
  const nose = await view(2900);
  expect
    .soft(
      nose(10, 89, (r, g, b) => r > 205 && g > 174 && r > b + 20),
      'sun on the granite buttress',
    )
    .toBeGreaterThan(700);
  expect
    .soft(
      dome(46, 96, (r, g, b) => r > 219 && r > b + 44 && g > 145),
      'last light on Half Dome',
    )
    .toBeGreaterThan(280);
  const drive = await view(140);
  expect
    .soft(
      drive(140, 244, (r, g, b) => b > r + 13 && b > g + 5 && r < 88),
      'cool tree shade on the approach',
    )
    .toBeGreaterThan(2400);
  expect
    .soft(
      drive(177, 268, (r, g, b) => r > g + 20 && g > b + 21 && r > 129),
      'gold lane markings under the canopy',
    )
    .toBeGreaterThan(520);
  expect
    .soft(
      nose(136, 180, (r, g, b) => r > 187 && r > g + 57 && g > b + 27),
      'orange poppies beside the split rails',
    )
    .toBeGreaterThan(55);
  const bridge = await view(6910);
  expect
    .soft(
      bridge(68, 192, (r, g, b) => g > r + 26 && b > r + 14 && g >= b && g > 71),
      'green reach of the Merced below the crossing',
    )
    .toBeGreaterThan(1600);
  const falls = await view(9640);
  expect
    .soft(
      falls(76, 139, (r, g, b) => r > g + 12 && g > b + 6 && r < 125, 333, 460),
      'timber roof and truss to the right of the cyclist at Stop 6',
    )
    .toBeGreaterThan(80);
  const whitewater = (r: number, g: number, b: number) => b > 205 && r > 180 && g > 200 && b >= r;
  expect
    .soft(falls(35, 119, whitewater, 157, 219), 'unbroken white water over the rock shelf')
    .toBeGreaterThan(870);
  const veil = await view(4820);
  expect
    .soft(veil(83, 139, whitewater, 253, 330), 'windblown spray below Bridalveil')
    .toBeGreaterThan(510);
});

test('reduced motion holds the grove and flock through changes in distance', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(yosemiteValleyCourseMap, 140, { page, api, bluetooth, worldRide });
  for (const [at, pose] of [
    [140, 'groveLight'],
    [2900, 'bankAngle'],
  ] as const) {
    await worldRide.startAt(at);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(at, 0);
    const value = await worldRide.coursePose(pose);
    expect(value).not.toBeNull();
    await worldRide.startAt(at + 10);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(at + 10, 0);
    expect(await worldRide.coursePose(pose)).toBe(value);
  }
});
