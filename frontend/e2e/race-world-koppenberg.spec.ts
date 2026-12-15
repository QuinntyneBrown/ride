// L2-2150. Each moving landmark follows the ride clock while it is in view.
import { koppenbergCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(koppenbergCourseMap, [
    ['Flanders lion flag', 3740, 'lionFold'],
    ['Koppenberg barrier spectator', 3740, 'spectatorLean'],
    ['Melden valley mist', 5320, 'valleyMistOffset'],
  ]),
);

test(
  'a grazing cow and a marshal move at the start of the climb',
  movingLandmarks(koppenbergCourseMap, [
    ['cow by the gate', 80, 'grazingNeck'],
    ['marshal at the arrow', 1060, 'marshalSignal'],
  ]),
);

test(
  'a photographer raises a camera and a supporter claps by the cobbles',
  movingLandmarks(koppenbergCourseMap, [
    ['camera at the ramp', 2390, 'cameraLift'],
    ['hands on the bank', 3740, 'clapAngle'],
  ]),
);

test(
  'a woodpecker flies past the trees and a wheel spins in Melden',
  movingLandmarks(koppenbergCourseMap, [
    ['woodpecker in Koppenbergbos', 4900, 'woodpeckerWing'],
    ['wheel on the café wall', 5320, 'cafeRim'],
  ]),
);

test('all nine movements hold in reduced motion', async ({ page, api, bluetooth, worldRide }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(koppenbergCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'grazingNeck'],
    [1060, 'marshalSignal'],
    [2390, 'cameraLift'],
    [3740, 'clapAngle'],
    [4900, 'woodpeckerWing'],
    [5320, 'cafeRim'],
    [3740, 'lionFold'],
    [3740, 'spectatorLean'],
    [5320, 'valleyMistOffset'],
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
    // Compare the same spectator as the moving window crosses the next row.
    if (part === 'spectatorLean' || part === 'valleyMistOffset') await advance(metres);
    expect(await worldRide.coursePose(part), part).toBe(initial);
  }
  await advance(2978);
  for (const [, part] of views) {
    if (part !== 'valleyMistOffset') expect(await worldRide.coursePose(part), part).toBeNull();
  }
});

test.describe('Koppenberg Cobbles chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view passes the steep ramp and crest',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(koppenbergCourseMap, 80, {
          api,
          page,
          bluetooth,
          worldRide,
        });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [80, 124, 1060, 1110, 2390, 2438, 3740, 3780, 4900, 4954, 5320, 5370]) {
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
