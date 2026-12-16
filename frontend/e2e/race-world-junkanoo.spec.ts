// L2-2146. Each moving landmark follows the ride clock while it is in view.
import { junkanooCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(junkanooCourseMap, [
    ['Valley Boys lead costume', 2310, 'rushCrown'],
    ['Bay Street goatskin drummer', 4760, 'drumHand'],
    ['Roots cowbell player', 9480, 'cowbellHand'],
  ]),
);

test(
  'the hand fan and costume petals move above the crowd',
  movingLandmarks(junkanooCourseMap, [
    ['fan in the stands', 80, 'crowdFan'],
    ['petals at Valley Boys', 2310, 'petalLean'],
  ]),
);

test(
  'a slide advances on the trombone and the national flag ripples',
  movingLandmarks(junkanooCourseMap, [
    ['trombone with the drummers', 4760, 'slideReach'],
    ['flag above Parliament', 7240, 'flagFold'],
  ]),
);

test(
  'a dancer lunges by the banner and a launch rocks off the pier',
  movingLandmarks(junkanooCourseMap, [
    ['Roots dancer', 9480, 'danceStep'],
    ['launch at the wharf', 12120, 'tenderSwell'],
  ]),
);

test('all nine movements hold in reduced motion', async ({ page, api, bluetooth, worldRide }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(junkanooCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'crowdFan'],
    [2310, 'petalLean'],
    [4760, 'slideReach'],
    [7240, 'flagFold'],
    [9480, 'danceStep'],
    [12120, 'tenderSwell'],
    [2310, 'rushCrown'],
    [4760, 'drumHand'],
    [9480, 'cowbellHand'],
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
  await advance(6125);
  for (const [, part] of views) {
    expect(await worldRide.coursePose(part), part).toBeNull();
  }
});

test.describe('Junkanoo, Nassau chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel as the view turns toward Parliament and the wharf',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(junkanooCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [80, 138, 2310, 2348, 4760, 4814, 7240, 7280, 9480, 9536, 12120, 12150]) {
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
