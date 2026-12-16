/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Mesh, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';

it('marks both shoulders and keeps the Wicklow landmarks clear of the ground', async () => {
  const path = 'projects/ride/public/courses/wicklow';
  const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();

  // Landmarks measured along the local tangent of the hillside or bank.
  function roof(at: number, forward: number, left: number, radius: number) {
    const { x, z, heading } = course.place(at);
    const dx = -Math.sin(heading);
    const dz = -Math.cos(heading);
    const cx = x + forward * dx + left * dz;
    const cz = z + forward * dz - left * dx;
    let top = -Infinity;
    const p = new Vector3();
    scene.traverse((mesh) => {
      if (!(mesh instanceof Mesh)) return;
      const vertices = mesh.geometry.getAttribute('position');
      for (let i = 0; i < vertices.count; i++) {
        p.fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld);
        if ((p.x - cx) ** 2 + (p.z - cz) ** 2 < radius ** 2) top = Math.max(top, p.y);
      }
    });
    return top;
  }
  // R756 paint endpoints and the summit interpretation panel.
  for (const side of [-1, 1]) {
    expect.soft(roof(140, 1, side * 2.81, 0.17)).toBeGreaterThan(course.place(141).y + 0.03);
  }
  expect.soft(roof(10172, 0, 13, 1.7)).toBeGreaterThan(course.place(10172).y + 1);
  // The remains of the Old Hero office rise above the descending moor.
  expect.soft(roof(12085, 0, -13, 3)).toBeGreaterThan(course.place(12085).y + 1.5);
  // The far bank rises above the lake.
  expect.soft(roof(14951, 0, -300, 32)).toBeGreaterThan(190);
  const farm = course.place(174);
  expect.soft(roof(174, 0, 12, 2)).toBeGreaterThan(farm.y + 4);
  expect.soft(roof(8680, 109, 90, 7)).toBeGreaterThan(455 + 8);
  expect.soft(roof(14951, -14, -30, 2)).toBeGreaterThan(course.place(14951).y + 7);
});
