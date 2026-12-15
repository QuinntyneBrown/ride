/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Mesh, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';

const path = 'projects/ride/public/courses/montroyal';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));

it('keeps the summit lattice, lake house roof folds and road cut in the shipped scenery', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const vertex = new Vector3();
  const bounds = [
    { label: 'summit lattice', at: course.place(18696, 21), radius: 2.1, minimum: 29.5 },
    { label: 'upper terrace roof', at: course.place(13076, -69), radius: 4.4, minimum: 5.4 },
    { label: 'limestone at the bend', at: course.place(4444, 10), radius: 2.6, minimum: 6.5 },
  ];
  const tops = bounds.map(() => -Infinity);
  scene.traverse((object) => {
    if (!(object instanceof Mesh) || object.name.startsWith('RoyalWoods')) return;
    bounds.forEach(({ at, radius }, j) => {
      const points = object.geometry.getAttribute('position');
      for (let i = 0; i < points.count; i++) {
        vertex.fromBufferAttribute(points, i).applyMatrix4(object.matrixWorld);
        if (Math.hypot(vertex.x - at.x, vertex.z - at.z) <= radius)
          tops[j] = Math.max(tops[j]!, vertex.y - at.y);
      }
    });
  });
  bounds.forEach(({ label, minimum }, j) => expect.soft(tops[j], label).toBeGreaterThan(minimum));
});
