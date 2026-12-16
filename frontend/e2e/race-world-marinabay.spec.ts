// Issue #2160. Each moving landmark follows the ride clock while it is in view.
import { marinabayCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Marina Bay moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(marinabayCourseMap, [
    ['promenade jogger', 80, 'joggerStation'],
    ['Supertree crown lighting', 7580, 'groveHue'],
    ['Singapore Flyer capsule', 10120, 'capsuleHeight'],
  ]),
);

test(
  'Marina Bay promenade, fountain, stage and bridge move and freeze on pause',
  movingLandmarks(marinabayCourseMap, [
    ['runner’s stride', 80, 'footLift'],
    ['river boat', 80, 'boatPosition'],
    ['fountain spray', 1840, 'jetHeight'],
    ['outdoor theatre lighting', 3620, 'stageBeam'],
    ['blue Helix lights', 5360, 'helixLight'],
  ]),
);

test('Marina Bay keeps all six scenes still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(marinabayCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'joggerStation'],
    [80, 'footLift'],
    [80, 'boatPosition'],
    [1840, 'jetHeight'],
    [3620, 'stageBeam'],
    [5360, 'helixLight'],
    [7580, 'groveHue'],
    [10120, 'capsuleHeight'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(part);
    await expect.poll(pose).not.toBeNull();
    const held = await pose();
    await page.evaluate(
      () =>
        new Promise<void>((done) => {
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => done())),
          );
        }),
    );
    expect(await pose(), part).toBe(held);
  }
});

test.describe('Marina Bay chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });

  test('keeps the bicycle clear of the route panel and eases past each sightline', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(marinabayCourseMap, 80, { api, page, bluetooth, worldRide });
    const panel = await race.routePanel.boundingBox();
    let previousDistance = 0;
    let previousMetres = -10;
    for (const m of [
      80, 1840, 1864, 1865, 1866, 1867, 1868, 1869, 1870, 3620, 5360, 7580, 10088, 10120,
    ]) {
      await worldRide.startAt(m);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, String(m))
        .toBeLessThan(panel!.y - 12);
      const distance = await worldRide.coursePose('chaseDistance');
      expect(distance).not.toBeNull();
      // Camera and rider share the clear strip between the roadside lamps.
      // The old SkyPark view put the camera inside a promenade palm.
      const lane = await worldRide.coursePose('cameraLane');
      expect.soft(lane, 'sightline at ' + m).not.toBeNull();
      if (lane !== null) expect.soft(Math.abs(lane), 'side offset at ' + m).toBeLessThan(4);
      if (m === previousMetres + 1)
        expect.soft(Math.abs(distance! - previousDistance), 'chase step at ' + m).toBeLessThan(0.4);
      previousDistance = distance!;
      previousMetres = m;
    }
  });
});
