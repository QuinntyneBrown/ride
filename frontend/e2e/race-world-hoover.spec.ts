// L2-2137. The crest visitor and road shimmer follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { hooverCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['visitor walking along the crest', 4910, 'visitorMetres'],
  ['shimmer over the exposed lake road', 10630, 'heatPhase'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(hooverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBeNull();
    const first = await worldRide.hooverDetail(part);
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.hooverDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.hooverDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.hooverDetail(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['downstream bypass arch', 4340, 'archX'],
  ['intake tower crown', 4910, 'intakeX'],
] as const) {
  test('the dam road frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(hooverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.hooverDetail(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}

test(
  'a flowering creosote branch and a bighorn move above the approach',
  movingLandmarks(hooverCourseMap, [
    ['creosote by the turnout', 80, 'creosoteBend'],
    ['desert ram above the hairpin', 2310, 'ramLook'],
  ]),
);

test(
  'a raven banks below the bridge and a visitor points out the clocks',
  movingLandmarks(hooverCourseMap, [
    ['raven over the Colorado', 4340, 'ravenWing'],
    ['visitor pointing from the sidewalk', 4910, 'visitorPoint'],
  ]),
);

test(
  'the plaza flag and sternwheel move on the way to Lake Mead',
  movingLandmarks(hooverCourseMap, [
    ['flag above the winged figures', 5090, 'plazaFold'],
    ['sternwheel against Fortification Hill', 10630, 'sternwheel'],
  ]),
);

test('reduced motion stills the six views, the visitor and the heat', async ({
  api,
  page,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(hooverCourseMap, 80, { api, page, bluetooth, worldRide });
  const views = [
    [80, 'creosoteBend'],
    [2310, 'ramLook'],
    [4340, 'ravenWing'],
    [4910, 'visitorPoint'],
    [5090, 'plazaFold'],
    [10630, 'sternwheel'],
  ] as const;
  const advance = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [station, key] of [...views, [4910, 'visitorMetres'], [10630, 'heatPhase']] as const) {
    await advance(station);
    const first = await worldRide.coursePose(key);
    expect(first, key).not.toBeNull();
    await advance(station + 6);
    expect(await worldRide.coursePose(key), key).toBe(first);
  }
  await advance(7200);
  for (const [, key] of views) expect(await worldRide.coursePose(key), key).toBeNull();
});

test.describe('Hoover Dam chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view passes the switchback, dam crest and shore',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(hooverCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [
          80, 150, 685, 1490, 2310, 2390, 3230, 4340, 4430, 4908, 4910, 4975, 5090, 5096, 5108,
          5160, 7608, 10630, 10690,
        ]) {
          await worldRide.startAt(at);
          await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 0);
          expect
            .soft((await worldRide.courseBike()).rearTyreY * 768, String(at))
            .toBeLessThan(panel!.y - 12);
          // Keep the jersey in the middle third as the lens pans from the bridge to the towers.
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
