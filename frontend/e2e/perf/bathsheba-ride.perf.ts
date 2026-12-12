import { writeFile } from 'node:fs/promises';
import { bathshebaCourseMap } from '../fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

test('Compare the Bathsheba opening, reef and first 90 rpm effort', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, bathshebaCourseMap.id, 'mode=solo', {
    catalogue: [bathshebaCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const version = process.env['BATHSHEBA_CAPTURE'] ?? '2470-after';
  const cdp = await page.context().newCDPSession(page);
  const capture = async (name: string) => {
    await page.clock.runFor(64);
    const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91 });
    await writeFile(
      '../docs/screenshots/bathsheba-barbados/' + version + '-' + name + '.jpg',
      Buffer.from(frame.data, 'base64'),
    );
  };
  for (const [name, km] of [
    ['village', 0.08],
    ['soup-bowl', 1.23],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(14));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(80));
      // The baseline integrates distance on animation frames and caps each step at
      // 250 ms. Keep it in step with the HUD when advancing the simulated clock.
      for (let frame = 0; frame < 5; frame++) await page.clock.fastForward(200);
    }
    await capture(name);
  }
  while ((await race.intervalLabel.textContent())?.trim() !== 'Recover') {
    await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(80));
    await page.clock.fastForward(1000);
  }
  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(11));
  await page.clock.fastForward(119000);
  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(14));
  await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
  await page.clock.fastForward(2000);
  await expect(race.intervalLabel).toHaveText('Work');
  await capture('pace');
  await cdp.detach();
});
