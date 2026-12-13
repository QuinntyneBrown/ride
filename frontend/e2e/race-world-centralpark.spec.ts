// L2-064. Park Drive traffic follows the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { centralParkCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['hansom carriage', 80, 'horseStride'],
  ['club rider on Park Drive', 2000, 'clubDistance'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(centralParkCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });

    const first = await worldRide.parkMotion(part);
    await expect.poll(() => worldRide.parkMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.parkMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.parkMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(held);
  });
}

test('Park Drive loads both detailed canopy portraits together within the original transfer size', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const canopy = page.waitForResponse((response) =>
    response.url().endsWith('/centralpark-canopy.webp'),
  );
  await enterCourse(centralParkCourseMap, 80, { api, bluetooth, page, worldRide });
  const response = await canopy;
  expect(response.ok()).toBe(true);
  const bytes = await response.body();
  expect(bytes.length).toBeLessThanOrEqual(217486);
  const size = await page.evaluate(async (base64) => {
    const data = Uint8Array.from(atob(base64), (char) => char.charCodeAt(0));
    const image = await createImageBitmap(new Blob([data], { type: 'image/webp' }));
    const { width, height } = image;
    image.close();
    return { width, height };
  }, bytes.toString('base64'));
  expect(size.width).toBe(2 * size.height);
  expect(size.height).toBeGreaterThan(512);
});
