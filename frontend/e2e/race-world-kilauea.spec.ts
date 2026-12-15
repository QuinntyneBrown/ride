// L2-2147. Each moving landmark follows the ride clock while it is in view.
import { kilaueaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kilaueaCourseMap, [
    ['Wahinekapu vent', 1540, 'ventRise'],
    ['Sulphur Banks fumarole', 2620, 'sulphurDrift'],
    ['Halemaʻumaʻu lava lake', 5680, 'lakeGlow'],
  ]),
);

test(
  'Kīlauea crust and plume follow the ride clock and hold on pause',
  movingLandmarks(kilaueaCourseMap, [
    ['lava spilling over the crust', 5680, 'founderingEdge'],
    ['the underlit plume', 7240, 'rimPlume'],
  ]),
);

test('Kīlauea holds the lake, crust and plume in reduced motion', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(kilaueaCourseMap, 5680, { api, bluetooth, page, worldRide });
  for (const metres of [5680, 7240]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    for (const part of ['founderingEdge', 'rimPlume', 'lakeGlow']) {
      const pose = () => worldRide.coursePose(part);
      await expect.poll(pose).not.toBeNull();
      const held = await pose();
      await page.evaluate(
        () =>
          new Promise<void>((done) => {
            requestAnimationFrame(() => requestAnimationFrame(() => done()));
          }),
      );
      expect(await pose(), part).toBe(held);
    }
  }
});

test.describe('Kīlauea chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('keeps the bike facing up the road as each vent, the tube and the overlooks pass', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(kilaueaCourseMap, 1400, { api, bluetooth, page, worldRide });
    const panel = await race.routePanel.boundingBox();
    expect(panel).not.toBeNull();

    async function shoulderSpan(metres: number) {
      await worldRide.startAt(metres);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
      const left = await worldRide.coursePose('leftShoulderX');
      const right = await worldRide.coursePose('rightShoulderX');
      expect(left).not.toBeNull();
      expect(right).not.toBeNull();
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, 'tyre at ' + metres + ' m')
        .toBeLessThan(panel!.y - 12);
      return right! - left!;
    }

    // As a fixed point passes beside the bike the shoulders can overlap, then
    // reverse order. Allow the wider overlook framing, but keep a rear view.
    for (const [approach, views, minimum] of [
      [1400, [1540, 1554, 1558, 1560], 0.7],
      [2480, [2620, 2634, 2638, 2640], 0.7],
      [3820, [3940, 3964, 3968, 3970], 0.7],
      [5360, [5680, 5788, 5820, 7210, 7240, 7290], 0.5],
    ] as const) {
      const width = await shoulderSpan(approach);
      expect(width).toBeGreaterThan(0);
      for (const metres of views) {
        expect
          .soft(await shoulderSpan(metres), 'jersey at ' + metres + ' m')
          .toBeGreaterThan(width * minimum);
      }
    }
  });
});
