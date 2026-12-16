// L2-2154. Each moving landmark follows the ride clock while it is in view.
import { lakeLouiseCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(lakeLouiseCourseMap, [
    ['Lake Louise canoe paddle', 1220, 'canoeStroke'],
    ['lakeshore hiker with poles', 2680, 'hikerStride'],
    ['Bow Valley road cyclist', 4140, 'valleyCyclist'],
  ]),
);

test(
  'wind folds the flag and the dock attendant waves to the boats',
  movingLandmarks(lakeLouiseCourseMap, [
    ['flag on the Château', 80, 'flagFold'],
    ['dock attendant', 1220, 'dockSignal'],
  ]),
);

test(
  'a nutcracker crosses the lake and foam flows below the bridge',
  movingLandmarks(lakeLouiseCourseMap, [
    ['Clark’s nutcracker', 2680, 'nutcrackerWing'],
    ['foam over the ledges', 4140, 'creekRipple'],
  ]),
);

test(
  'a visitor takes a photo and fireweed leans into the wind',
  movingLandmarks(lakeLouiseCourseMap, [
    ['Fairview photographer', 5860, 'cameraLift'],
    ['roadside fireweed', 7520, 'fireweedLean'],
  ]),
);

test('all nine movements hold in reduced motion', async ({ page, api, bluetooth, worldRide }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(lakeLouiseCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'flagFold'],
    [1220, 'dockSignal'],
    [2680, 'nutcrackerWing'],
    [4140, 'creekRipple'],
    [5860, 'cameraLift'],
    [7520, 'fireweedLean'],
    [1220, 'canoeStroke'],
    [2680, 'hikerStride'],
    [4140, 'valleyCyclist'],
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
  await advance(6715);
  for (const [, part] of views) {
    if (part !== 'valleyCyclist' && part !== 'hikerStride')
      expect(await worldRide.coursePose(part), part).toBeNull();
  }
});

test.describe('Lake Louise chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view turns to the lake',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(lakeLouiseCourseMap, 80, {
          api,
          page,
          bluetooth,
          worldRide,
        });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [80, 144, 1220, 1252, 2680, 2750, 4140, 4200, 5860, 5908, 7520, 7570]) {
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
