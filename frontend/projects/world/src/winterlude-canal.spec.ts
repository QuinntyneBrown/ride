/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Mesh, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';

it('puts the lit ice gallery and market beside both approaches in the shipping Winterlude map', async () => {
  const path = 'projects/ride/public/courses/winterlude';
  const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const point = new Vector3();
  for (const metres of [10, 11320]) {
    const rider = course.place(metres);
    const x = Math.sin(rider.heading);
    const z = Math.cos(rider.heading);
    let top = 0;
    let nearest = Infinity;
    let lights = 0;
    scene.traverse((mesh) => {
      if (!(mesh instanceof Mesh)) return;
      const dragon = mesh.name.startsWith('RideauDragon');
      if (!dragon && !mesh.name.startsWith('Glow')) return;
      const vertices = mesh.geometry.getAttribute('position');
      for (let i = 0; i < vertices.count; i++) {
        point.fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld);
        const dx = point.x - rider.x;
        const dz = point.z - rider.z;
        const lane = dx * z - dz * x;
        if (Math.abs(dx * x + dz * z) > 12 || Math.abs(lane) > 15) continue;
        if (dragon) {
          top = Math.max(top, point.y - rider.y);
          nearest = Math.min(nearest, lane);
        } else if (lane < -4 && point.y > rider.y + 1) {
          lights++;
        }
      }
    });
    expect.soft(top).toBeGreaterThan(3);
    expect.soft(nearest).toBeGreaterThan(4);
    expect.soft(nearest).toBeLessThan(8);
    expect.soft(lights).toBeGreaterThan(0);
  }
});
