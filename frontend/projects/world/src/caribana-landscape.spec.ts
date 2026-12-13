/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Group, InstancedMesh, Matrix4 } from 'three/webgpu';
import { loadScenicModels } from './world-street-models';
import { expect, it, vi } from 'vitest';
import { paradeGardens } from './world-caribana-tablet';

it('keeps planted areas behind the parade rails on the same 24 m chords as the asphalt', async () => {
  const group = new Group();
  const loader = vi.spyOn(GLTFLoader.prototype, 'loadAsync').mockImplementation(function (
    this: GLTFLoader,
    path,
  ) {
    return this.parseAsync(
      Uint8Array.from(readFileSync('projects/ride/public/' + path)).buffer,
      '',
    );
  });
  const models = await loadScenicModels(['festival', 'planter', 'oak', 'hydrangea']).finally(() =>
    loader.mockRestore(),
  );
  expect(models.size).toBe(4);
  const tree = models.get('oak')!;
  tree.computeBoundingBox();
  expect(tree.boundingBox!.max.y).toBeGreaterThan(4);
  expect(tree.hasAttribute('normal')).toBe(true);
  expect(tree.hasAttribute('color')).toBe(true);
  const gardens = paradeGardens(group, models);
  const matrix = new Matrix4();
  const height = (m: number) => m * m * 0.0002;
  function positions(s: number) {
    gardens.place(s, height);
    const result: number[][] = [];
    for (const mesh of group.children) {
      if (!(mesh instanceof InstancedMesh) || mesh.name !== 'planter') continue;
      for (let index = 0; index < mesh.count; index++) {
        mesh.getMatrixAt(index, matrix);
        const x = matrix.elements[12];
        const y = matrix.elements[13];
        const ahead = -matrix.elements[14];
        const from = Math.floor((s + ahead) / 24) * 24 - s;
        const rise = height(from + 24) - height(from);
        expect(Math.abs(x)).toBeGreaterThan(7.45);
        expect(y).toBeCloseTo(height(from) + (rise * (ahead - from)) / 24 + 0.15, 5);
        result.push([x, y, ahead]);
      }
    }
    expect(result.length).toBeGreaterThan(4);
    return result;
  }
  try {
    expect(positions(357)).toEqual(positions(717));
  } finally {
    gardens.dispose();
  }
  expect(group.children).toHaveLength(0);
});
