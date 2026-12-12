import { writeFile } from 'node:fs/promises';
import { expect } from '../fixtures/test';
import type { RacePage } from '../pages/race.page';

// The mock site ships separately, so these views keep a copy under its own assets.
const mockWorlds: Readonly<Record<string, string>> = {
  'caribana-parade': 'caribana',
  'ibiza-sunset-strip': 'ibiza',
  'vice-city': 'vice',
};

/** Capture the live course at the world's chosen landmark, without the race panels. */
export async function saveChasePreview(race: RacePage, asset: string): Promise<Buffer> {
  await expect(race.world).toBeVisible();
  await expect(race.cadence).toBeVisible();
  await expect(race.intervalTargets).toBeVisible();
  await expect(race.intervalTargets).toHaveText(/\d+ rpm · Target resistance \d+/);
  expect(await race.cadenceContrast()).toBeGreaterThanOrEqual(4.5);
  const frame = await race.chasePreview();
  await writeFile('projects/ride/public/maps/' + asset, frame);
  const suffix = asset.endsWith('-photo.jpg') ? '-photo.jpg' : '.jpg';
  const mock = mockWorlds[asset.slice(0, -suffix.length)];
  if (mock) await writeFile('../docs/mocks/assets/images/worlds/' + mock + suffix, frame);
  return frame;
}
