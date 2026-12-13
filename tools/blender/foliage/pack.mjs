import { fileURLToPath } from 'node:url';
import { packTextures } from '../pack-textures.mjs';

await packTextures(
  fileURLToPath(new URL('centralpark.json', import.meta.url)),
  process.argv.includes('--check'),
);
