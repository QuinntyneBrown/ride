/// <reference types="node" />
import { readFileSync, readdirSync } from 'node:fs';
import { expect, it, vi } from 'vitest';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadScenicModels } from './world-street-models';
import { parseCourse } from './course';

const sources = '../tools/blender/landscapes/';
const maps = 'projects/ride/public/courses/';
it('rejects broken, unordered or in-lane scenery while keeping older courses valid', () => {
  const original = JSON.parse(readFileSync(maps + 'stanleypark.course.json', 'utf8'));
  expect(parseCourse(original).landscape).toBeUndefined();
  const edge = original.roadHalfWidth + 1;
  const withSites = (sites: number[]) => ({
    ...original,
    landscape: [{ model: 'fir', kind: 'tree', sites }],
  });
  for (const sites of [
    [1, edge],
    [1, 0, 0],
    [2, edge, 0, 1, edge, 0],
    [3, edge, NaN],
  ]) {
    expect(() => parseCourse(withSites(sites))).toThrow('Invalid course landscape');
  }
  expect(parseCourse(withSites([1, edge, 0])).landscape).toHaveLength(1);
});

for (const spec of readdirSync(sources).filter((name) => name.endsWith('.json'))) {
  const id = spec.slice(0, -5);
  it(
    'keeps ' + id + ' landscape models off the racing surface from the start to the finish',
    () => {
      const file = parseCourse(JSON.parse(readFileSync(maps + id + '.course.json', 'utf8')));
      const profile = JSON.parse(readFileSync(sources + spec, 'utf8'));
      const groups = file.landscape;
      expect(groups?.map((g) => g.model)).toEqual(profile.models);
      for (const { sites } of groups!) {
        expect(sites.length).toBeGreaterThan(0);
        expect(sites.length % 3).toBe(0);
        let last = -Infinity;
        for (let i = 0; i < sites.length; i += 3) {
          const at = sites[i]!,
            across = sites[i + 1]!,
            rise = sites[i + 2]!;
          if (!(
            at >= last &&
            at <= file.lengthMetres &&
            Math.abs(across) > file.roadHalfWidth &&
            Math.abs(rise) <= 3.5
          ))
            throw Error('Invalid site near ' + at);
          last = at;
        }
      }
    },
  );
}

it('keeps the route available if the optional library is offline', async () => {
  const loader = vi
    .spyOn(GLTFLoader.prototype, 'loadAsync')
    .mockRejectedValueOnce(new Error('offline'));
  try {
    expect((await loadScenicModels(['fir'])).size).toBe(0);
  } finally {
    loader.mockRestore();
  }
});
