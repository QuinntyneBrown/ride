import { writeFile } from 'node:fs/promises';
import { zoncolanOvaroCourseMap } from '../fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';

test.use({
  viewport: { width: 1024, height: 768 },
  deviceScaleFactor: 1,
  isMobile: true,
  hasTouch: true,
});

test('Compare the Ovaro opening, ramp, summit and change to 100 rpm effort', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, zoncolanOvaroCourseMap.id, 'mode=solo', {
    catalogue: [zoncolanOvaroCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const version = process.env['ZONCOLAN_CAPTURE'] ?? '2647-after';
  const cdp = await page.context().newCDPSession(page);
  const capture = async (name: string) => {
    await page.clock.runFor(64);
    const frame = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 91 });
    await writeFile(
      '../docs/screenshots/monte-zoncolan/' + version + '-' + name + '.jpg',
      Buffer.from(frame.data, 'base64'),
    );
  };
  for (const [name, km, rpm] of [
    ['ovaro', 0.14, 80],
    ['ramp', 4.91, 80],
    ['pace', 5.02, 100],
    ['finish', 12.18, 100],
  ] as const) {
    while (parseFloat((await race.distance.textContent())!) < km) {
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
      await page.clock.fastForward(1000);
    }
    await capture(name);
  }
  await cdp.detach();
});
