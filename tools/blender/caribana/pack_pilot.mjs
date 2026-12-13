// Preserve the original Caribana rebuild command.
import { fileURLToPath } from 'node:url';
import { packTextures } from '../pack-textures.mjs';

await packTextures(
  fileURLToPath(new URL('textures.json', import.meta.url)),
  process.argv.includes('--check'),
);
