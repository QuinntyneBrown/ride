// L2-065. The park shuttle and the cloud shadows follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { grandcanyonCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['shuttle entering Navajo Point', 10160, 'shuttleMetres'],
  ['cloud shadow over Moran Point', 4480, 'cloudShadow'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(grandcanyonCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBeNull();
    const first = await worldRide.grandcanyonMotion(part);
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.grandcanyonMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.grandcanyonMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.grandcanyonMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Colorado River at Lipan Point', 7220, 'riverX'],
  ['Grandview temple', 2050, 'templeX'],
  ['Desert View Watchtower', 13240, 'towerX'],
] as const) {
  test('the rim approach frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(grandcanyonCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect
      .poll(async () => Math.abs((await worldRide.grandcanyonMotion(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}

test(
  'the shuttle opens its doors and a hiker checks the map',
  movingLandmarks(grandcanyonCourseMap, [
    ['shuttle at the forest stop', 80, 'doorFold'],
    ['hiker at Grandview', 2050, 'mapAngle'],
  ]),
);

test(
  'a raven flies past Moran and a hawk banks above Lipan',
  movingLandmarks(grandcanyonCourseMap, [
    ['raven coming over the limestone', 4480, 'ravenWing'],
    ['red-tailed hawk at Lipan', 7220, 'hawkBank'],
  ]),
);

test(
  'a visitor takes a picture and a ranger gestures to the audience',
  movingLandmarks(grandcanyonCourseMap, [
    ['phone at Navajo', 10160, 'phoneLift'],
    ['ranger by the Watchtower', 13240, 'talkGesture'],
  ]),
);

test('the six overlook movements stop in reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(grandcanyonCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'doorFold'],
    [2050, 'mapAngle'],
    [4480, 'ravenWing'],
    [7220, 'hawkBank'],
    [10160, 'phoneLift'],
    [13240, 'talkGesture'],
  ] as const;
  const approach = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of [
    ...views,
    [4480, 'cloudShadow'],
    [10160, 'shuttleMetres'],
  ] as const) {
    await approach(metres);
    const current = await worldRide.coursePose(part);
    expect(current, part).not.toBeNull();
    await approach(metres + 4);
    expect(await worldRide.coursePose(part), part).toBe(current);
  }
  await approach(5470);
  for (const [, part] of views) expect(await worldRide.coursePose(part), part).toBeNull();
});

test.describe('Grand Canyon South Rim chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view turns toward the river and tower',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(grandcanyonCourseMap, 80, {
          api,
          page,
          bluetooth,
          worldRide,
        });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [
          80, 146, 510, 2050, 2092, 2128, 4312, 4480, 4542, 4560, 7117, 7220, 7285, 8580, 10160,
          10210, 13208, 13240, 13300, 13400,
        ]) {
          await worldRide.startAt(at);
          await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 0);
          expect
            .soft((await worldRide.courseBike()).rearTyreY * 768, String(at))
            .toBeLessThan(panel!.y - 12);
          expect
            .soft(await worldRide.coursePose('leftShoulderX'), String(at))
            .toBeGreaterThan(1 / 3);
          expect.soft(await worldRide.coursePose('rightShoulderX'), String(at)).toBeLessThan(2 / 3);
          if (reduced)
            expect
              .soft(await worldRide.coursePose('chaseDistance'), String(at))
              .toBeCloseTo(reference!, 1);
        }
      },
    );
  }
});
