// L2-2162. Each moving landmark follows the ride clock while it is in view.
import { maunakeaCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(maunakeaCourseMap, [
    ['māmane cloud bank', 4420, 'cloudDrift'],
    ['summit road service vehicle', 14740, 'serviceStation'],
    ['Gemini enclosure', 25240, 'enclosureAngle'],
  ]),
);

test(
  'the wind bends the grass and an ʻamakihi crosses the māmane',
  movingLandmarks(maunakeaCourseMap, [
    ['grass on the saddle', 80, 'tussockLean'],
    ['ʻamakihi wing', 4420, 'wingAngle'],
  ]),
);

test(
  'the station ranger and the loader move on ride time',
  movingLandmarks(maunakeaCourseMap, [
    ['ranger at the parking apron', 8980, 'rangerSignal'],
    ['loader beside the gravel', 14740, 'bucketPitch'],
  ]),
);

test(
  'the Subaru shutters and the wind sensor hold on pause',
  movingLandmarks(maunakeaCourseMap, [
    ['Subaru shutter', 21960, 'shutterGap'],
    ['summit weather monitor', 25240, 'weatherRotor'],
  ]),
);

test('the climb holds still in reduced motion and releases each view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(maunakeaCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'tussockLean'],
    [4420, 'wingAngle'],
    [4420, 'cloudDrift'],
    [8980, 'rangerSignal'],
    [14740, 'bucketPitch'],
    [14740, 'serviceStation'],
    [21960, 'shutterGap'],
    [25240, 'weatherRotor'],
    [25240, 'enclosureAngle'],
  ] as const;
  const advance = async (metres: number) => {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres(), { intervals: [16] }).toBeCloseTo(metres, 0);
  };
  for (const [metres, part] of views) {
    await advance(metres);
    const initial = await worldRide.coursePose(part);
    expect(initial, part).not.toBeNull();
    await advance(metres + 6);
    expect(await worldRide.coursePose(part), part).toBe(initial);
  }
  await advance(1214);
  for (const [, part] of views) expect(await worldRide.coursePose(part), part).toBeNull();
});

test.describe('Mauna Kea chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel when the view turns to the domes',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(maunakeaCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [
          80, 148, 4420, 4460, 8980, 9014, 14740, 14800, 21960, 22017, 25240, 25315,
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
