/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { InstancedMesh, Mesh, Texture, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';
import { StockTrain } from './lasseter-truck';

const path = 'projects/ride/public/courses/outback';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));

it('ships the two distinct roadhouses and three rock profiles on the correct sides of the highway', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const vertex = new Vector3();
  const bounds = [
    {
      label: 'Erldunda kangaroo',
      type: 'LasseterSigns',
      at: course.place(90, -7.65),
      radius: 2.3,
      minimum: 6,
    },
    {
      label: 'Curtin Springs arch',
      type: 'LasseterSigns',
      at: course.place(3634, 12),
      radius: 5.3,
      minimum: 3.9,
    },
    {
      label: 'Mount Conner',
      type: 'RedCentreRock',
      at: course.place(5620, -800),
      radius: 345,
      minimum: 132,
    },
    {
      label: 'Kata Tjuta',
      type: 'RedCentreRock',
      at: course.place(8070, -778),
      radius: 375,
      minimum: 135,
    },
    {
      label: 'Uluru',
      type: 'RedCentreRock',
      at: course.place(10365, 742),
      radius: 236,
      minimum: 153,
    },
  ];
  const tops = bounds.map(() => -Infinity);
  scene.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    bounds.forEach(({ type, at, radius }, j) => {
      if (!object.name.startsWith(type)) return;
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

it('keeps the tractor and three trailers in the opposing lane throughout the pass', () => {
  const signs = new Texture(),
    shade = new Texture();
  const train = new StockTrain(signs, shade);
  try {
    expect(train.children.length).toBe(4);
    const corner = new Vector3();
    let left = Infinity,
      right = -Infinity;
    // Query the moving meshes themselves, excluding translucent contact shadows.
    for (let d = 1725; d >= 1640; d -= 0.5) {
      train.drive(course, d);
      train.updateMatrixWorld(true);
      const axis = course.place(d);
      train.traverse((m) => {
        if (!(m instanceof InstancedMesh) || !m.count) return;
        m.computeBoundingBox();
        // Keep each section's bounds aligned to its chassis as the road curves.
        const box = m.boundingBox!;
        for (const x of [box.min.x, box.max.x])
          for (const y of [box.min.y, box.max.y])
            for (const z of [box.min.z, box.max.z]) {
              corner.set(x, y, z).applyMatrix4(m.matrixWorld);
              corner.x -= axis.x;
              corner.z -= axis.z;
              const lane = corner.x * Math.cos(axis.heading) - corner.z * Math.sin(axis.heading);
              left = Math.min(left, lane);
              right = Math.max(right, lane);
            }
      });
    }
    expect(left).toBeGreaterThan(0.2);
    expect(right).toBeLessThan(3.5);
  } finally {
    train.dispose();
    signs.dispose();
    shade.dispose();
  }
});
