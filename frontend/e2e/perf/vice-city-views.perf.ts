import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { maps } from '../fixtures/maps';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';
import { saveChasePreview } from './chase-preview';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

test('Vice City previews use the sunset course on Ocean Drive', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const map = maps.find((entry) => entry.id === 'vice-city')!;
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, map.id, 'mode=solo', {
    catalogue: [map],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  for (const [km, asset] of [
    [0.08, 'vice-city.jpg'],
    [0.526, 'vice-city-photo.jpg'],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      await page.clock.fastForward(250);
    }
    await page.clock.runFor(34);
    await saveChasePreview(race, asset);
  }
});
