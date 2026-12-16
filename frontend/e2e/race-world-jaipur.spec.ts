// L2-2143. Each moving landmark follows the ride clock while it is in view.
import { jaipurCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jaipurCourseMap, [
    ['Holi dancer', 4580, 'throwHeight'],
    ['bazaar rickshaw', 6210, 'rickshawPosition'],
    ['gulal cloud', 4580, 'powderRise'],
  ]),
);

test('the left-hand auto travels forward along Johari Bazaar', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(jaipurCourseMap, 6210, { api, bluetooth, page, worldRide });
  const position = () => worldRide.coursePose('rickshawPosition');
  await expect.poll(position).not.toBeNull();
  // The rider and the left-hand traffic both travel towards increasing X here.
  const first = await position();
  if (first === null) throw new Error('No auto-rickshaw in the market');
  await expect.poll(position).toBeGreaterThan(first + 0.1);
});

test('the nearest dancer releases gulal above the head', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(jaipurCourseMap, 4580, { api, bluetooth, page, worldRide });
  const hand = () => worldRide.coursePose('throwHeight');
  const frames = { intervals: [50] };
  await expect.poll(hand, frames).toBeLessThan(1.4);
  await expect.poll(hand, frames).toBeGreaterThan(1.8);
  await expect.poll(hand, frames).toBeLessThan(1.4);
});

test('reduced motion holds the throwing hand and powder as the bike passes', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(jaipurCourseMap, 4580, { api, bluetooth, page, worldRide });
  const pose = () =>
    Promise.all([worldRide.coursePose('throwHeight'), worldRide.coursePose('powderRise')]);
  await expect.poll(pose).toEqual([expect.any(Number), expect.any(Number)]);
  const held = await pose();
  await worldRide.startAt(4581);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(4581, 0);
  expect(await pose()).toEqual(held);
});
