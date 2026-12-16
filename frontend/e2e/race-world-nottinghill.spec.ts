// L2-2176. Each moving landmark follows the ride clock while it is in view.
import { nottingHillCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(nottingHillCourseMap, [
    ['confetti at the Westway', 4370, 'confettiFall'],
    ['cook at the drum grill', 5610, 'tongLift'],
    ['sound system selector', 2130, 'selectorCue'],
    ['steel pan stroke', 3090, 'panStrike'],
    ['Ladbroke Grove flag', 80, 'flagFold'],
    ['mas backpiece', 1040, 'plumeTilt'],
    ['feathered masquerader', 1040, 'masStep'],
    ['steel pan float', 3090, 'panTravel'],
    ['jerk grill smoke', 5610, 'smokeRise'],
  ]),
);

test('the detailed mas band loads within the original download and stays still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const atlas = (part: string) =>
    page
      .waitForResponse((r) => r.ok() && r.url().endsWith('/nottinghill-' + part + '.webp'))
      .then((r) => r.body());
  const [mas, crowd] = await Promise.all([
    atlas('mas'),
    atlas('crowd'),
    enterCourse(nottingHillCourseMap, 1040, { page, api, bluetooth, worldRide }),
  ]);
  expect(mas.length + crowd.length).toBeLessThanOrEqual(395772);
  const height = await page.evaluate(async (base64) => {
    const data = Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
    const image = await createImageBitmap(new Blob([data], { type: 'image/webp' }));
    const height = image.height;
    image.close();
    return height;
  }, mas.toString('base64'));
  expect(height).toBeGreaterThan(515);
  await expect.poll(() => worldRide.coursePose('masStep')).not.toBeNull();
  const pose = await worldRide.coursePose('masStep');
  await page.evaluate(
    () =>
      new Promise<void>((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
  );
  expect(await worldRide.coursePose('masStep')).toBe(pose);
});
