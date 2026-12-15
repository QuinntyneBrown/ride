// L2-2142. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { itenCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Iten training group', 2840, 'runnerStride'],
  ['boda-boda in Iten town', 12810, 'motorbikePosition'],
  ['grazing cattle on the highland farm', 5610, 'grazingHead'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(itenCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.itenDetail(part)).not.toBeNull();
    const first = await worldRide.itenDetail(part);
    await expect.poll(() => worldRide.itenDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.itenDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.itenDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.itenDetail(part)).not.toBe(held);
  });
}

test(
  'the crake feeds and the maize ripples along the road',
  movingLandmarks(itenCourseMap, [
    ['black crake by the culvert', 80, 'forageAngle'],
    ['stalks of maize at the field edge', 5610, 'maizeBend'],
  ]),
);

test(
  'a coach times the lap and a vendor reaches for fruit in town',
  movingLandmarks(itenCourseMap, [
    ['coach at Kamariny', 8720, 'watchArm'],
    ['stall vendor in the market', 12810, 'vendorReach'],
  ]),
);

test(
  'the paraglider banks above the Kerio rim',
  movingLandmarks(itenCourseMap, [['paraglider above the lookout', 16940, 'canopyYaw']]),
);

test('reduced motion holds all eight movements along the Iten course', async ({
  api,
  page,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(itenCourseMap, 80, { api, page, bluetooth, worldRide });
  const gates = [
    [80, 'forageAngle'],
    [2840, 'runnerStride'],
    [5610, 'maizeBend'],
    [5610, 'grazingHead'],
    [8720, 'watchArm'],
    [12810, 'vendorReach'],
    [12810, 'motorbikePosition'],
    [16940, 'canopyYaw'],
  ] as const;
  const advance = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of gates) {
    await advance(metres);
    const first = await worldRide.coursePose(part);
    expect(first, part).not.toBeNull();
    await advance(metres + 6);
    expect(await worldRide.coursePose(part), part).toBe(first);
  }
  await advance(4840);
  for (const [, part] of gates) expect(await worldRide.coursePose(part), part).toBeNull();
});

test.describe('Iten chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel on the Kamariny curve and Kerio rim',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(itenCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [
          80, 142, 2840, 2880, 5610, 5650, 5717, 5722.75, 8720, 8790, 12810, 12860, 16940, 16994,
        ]) {
          await worldRide.startAt(at);
          await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(at, 0);
          expect
            .soft((await worldRide.courseBike()).rearTyreY * 768, String(at))
            .toBeLessThan(panel!.y - 12);
          if (reduced)
            expect
              .soft(await worldRide.coursePose('chaseDistance'), String(at))
              .toBeCloseTo(reference!, 1);
        }
      },
    );
  }
});
