import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, extname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { repackGlbWithWebp } from './glb-webp.mjs';
import { renderTextures } from './render-textures.mjs';

const frontend = new URL('../../frontend/', import.meta.url);
const { chromium } = createRequire(new URL('package.json', frontend))('playwright');
const root = fileURLToPath(new URL('projects/ride/public/', frontend));

function destination(path, suffix) {
  const file = resolve(root, path);
  if (!file.startsWith(root) || extname(file) !== suffix)
    throw Error('Invalid asset destination: ' + path);
  return file;
}

export async function packTextures(manifest, check = false) {
  const { sources, textures, model } = JSON.parse(await readFile(manifest, 'utf8'));
  const inputs = {};
  for (const [name, path] of Object.entries(sources)) {
    const type = {
      '.jpg': 'jpeg',
      '.jpeg': 'jpeg',
      '.png': 'png',
      '.webp': 'webp',
    }[extname(path).toLowerCase()];
    if (!type) throw Error('Unsupported source: ' + path);
    const bytes = await readFile(resolve(dirname(manifest), path));
    inputs[name] = 'data:image/' + type + ';base64,' + bytes.toString('base64');
  }
  const browser = await chromium.launch();
  const outputs = new Map();
  try {
    const page = await browser.newPage({ offline: true });
    const data = await page.evaluate(renderTextures, {
      sources: inputs,
      textures,
    });
    const packed = {};
    for (const [name, recipe] of Object.entries(textures)) {
      const bytes = Buffer.from(data[name], 'base64');
      packed[name] = bytes;
      if (recipe.file) {
        const file = destination(recipe.file, '.webp');
        if (outputs.has(file)) throw Error('Duplicate output: ' + file);
        outputs.set(file, bytes);
      }
    }
    if (model) {
      const path = destination(model.file, '.glb');
      const images = {};
      for (const [image, name] of Object.entries(model.images)) {
        if (!packed[name]) throw Error('No recipe for ' + image);
        images[image] = packed[name];
      }
      outputs.set(path, repackGlbWithWebp(await readFile(path), images));
    }
  } finally {
    await browser.close();
  }
  if (!outputs.size) throw Error('No destinations in manifest');
  for (const [file, bytes] of outputs) {
    if (check) {
      if (!bytes.equals(await readFile(file))) throw Error('Packed output differs: ' + file);
    } else {
      await mkdir(dirname(file), { recursive: true });
      await writeFile(file, bytes);
    }
    console.log(check ? 'Matched' : 'Packed', file.slice(root.length), bytes.length, 'bytes');
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const [, , manifest, flag] = process.argv;
  if (!manifest || (flag && flag !== '--check') || process.argv.length > 4)
    throw Error('Usage: node tools/blender/pack-textures.mjs MANIFEST [--check]');
  await packTextures(resolve(manifest), flag === '--check');
}
