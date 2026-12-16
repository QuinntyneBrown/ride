// L2-2166. Each moving landmark follows the ride clock while it is in view.
import { monacoCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(monacoCourseMap, [
    ['Port Hercule yacht', 80, 'yachtRoll'],
    ['Casino Square fountain', 3220, 'fountainPhase'],
    ['pit lane safety car', 6540, 'safetyStation'],
  ]),
);

test(
  'the solar ferry and marshal move on ride time',
  movingLandmarks(monacoCourseMap, [
    ['Port Hercule solar ferry', 80, 'busTravel'],
    ['Tabac marshal', 1620, 'flagArc'],
  ]),
);

test(
  'the casino clock and tunnel launch move on ride time',
  movingLandmarks(monacoCourseMap, [
    ['Casino Square clock', 3220, 'clockHand'],
    ['launch beyond the tunnel arcade', 4860, 'skiffTravel'],
  ]),
);

test(
  'the timing board and stern flag hold on pause',
  movingLandmarks(monacoCourseMap, [
    ['pit timer', 6540, 'gantryTime'],
    ['flag below the Rock', 9320, 'sternFlag'],
  ]),
);

test('the harbour holds still in reduced motion and releases each view', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(monacoCourseMap, 80, { page, api, bluetooth, worldRide });
  const views = [
    [80, 'yachtRoll'],
    [80, 'busTravel'],
    [1620, 'flagArc'],
    [3220, 'fountainPhase'],
    [3220, 'clockHand'],
    [4860, 'skiffTravel'],
    [6540, 'safetyStation'],
    [6540, 'gantryTime'],
    [9320, 'sternFlag'],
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
  await advance(2081);
  for (const [, part] of views) expect(await worldRide.coursePose(part), part).toBeNull();
});

test.describe('Monaco chase camera', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance through all six bends'
        : 'the rear tyre clears the route panel when the view turns to the quay',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(monacoCourseMap, 80, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const reference = await worldRide.coursePose('chaseDistance');
        expect(reference).not.toBeNull();
        for (const at of [80, 112, 1620, 1660, 3220, 3271, 4860, 4905, 6540, 6576, 9320, 9410]) {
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
