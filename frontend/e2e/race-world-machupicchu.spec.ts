// Issue #2158. Each moving landmark follows the ride clock while it is in view.
import { machupicchuCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(machupicchuCourseMap, [
    ['Consettur shuttle on the Hiram Bingham road', 3880, 'shuttleStation'],
    ['Urubamba current', 1740, 'riverPhase'],
    ['cloud on the ridge', 6220, 'cloudPosition'],
  ]),
);

test(
  'the morpho flutters by the road bridge and a train crosses the river',
  movingLandmarks(machupicchuCourseMap, [
    ['morpho by the truss', 80, 'morphoAngle'],
    ['railway crossing', 1740, 'coachPosition'],
  ]),
);

test(
  'a guide signals at the steps and a hummingbird hovers in the canopy',
  movingLandmarks(machupicchuCourseMap, [
    ['guide by the steps', 3880, 'guideSignal'],
    ['collared inca wing', 6220, 'hummingbirdAngle'],
  ]),
);

test(
  'a llama grazes and a viscacha peers out from the stones',
  movingLandmarks(machupicchuCourseMap, [
    ['llama on a terrace', 8400, 'grazingAngle'],
    ['viscacha in the wall', 10370, 'earAngle'],
  ]),
);

test('reduced motion holds all nine movements while the rider passes the landmarks', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(machupicchuCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'morphoAngle'],
    [1740, 'coachPosition'],
    [3880, 'guideSignal'],
    [6220, 'hummingbirdAngle'],
    [8400, 'grazingAngle'],
    [10370, 'earAngle'],
    [3880, 'shuttleStation'],
    [1740, 'riverPhase'],
    [6220, 'cloudPosition'],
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
  await advance(7650);
  for (const [, part] of views) {
    if (part !== 'cloudPosition') expect(await worldRide.coursePose(part), part).toBeNull();
  }
});

test.describe('Machu Picchu Road chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view turns to the citadel',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(machupicchuCourseMap, 80, {
          api,
          page,
          bluetooth,
          worldRide,
        });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [80, 115, 1740, 1804, 3880, 3910, 6220, 6250, 8400, 8440, 10370, 10428]) {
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
