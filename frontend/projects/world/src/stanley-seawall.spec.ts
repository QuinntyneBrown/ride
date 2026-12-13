/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Mesh, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { expect, it, vi } from 'vitest';
import { Course } from './course';
import { StanleySeawall } from './stanley-seawall';

it('places the planted verge, lantern and deck lights beside the graded Stanley Park route', async () => {
  const path = 'projects/ride/public/courses/stanleypark';
  const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const point = new Vector3();
  const verge = course.place(100, -3.8);
  const lantern = course.place(2068, 7.4);
  const deck = course.place(6013);
  let foliage = false,
    beacon = false,
    lamps = false;
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh)) return;
    const glow = mesh.name.startsWith('Glow');
    if (!glow && !/^(Solid|Land|Leaves)_/.test(mesh.name)) return;
    const vertices = mesh.geometry.getAttribute('position');
    for (let i = 0; i < vertices.count; i++) {
      point.fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld);
      if (glow) {
        if (
          Math.hypot(point.x - lantern.x, point.z - lantern.z) < 1.8 &&
          Math.abs(point.y - lantern.y - 10) < 2
        )
          beacon = true;
        if (
          Math.hypot(point.x - deck.x, point.z - deck.z) < 25 &&
          Math.abs(point.y - deck.y - 26) < 3
        )
          lamps = true;
      } else if (
        Math.hypot(point.x - verge.x, point.z - verge.z) < 1.25 &&
        point.y > verge.y + 0.18 &&
        point.y < verge.y + 1.4
      )
        foliage = true;
    }
  });
  expect.soft(foliage).toBe(true);
  expect.soft(beacon).toBe(true);
  expect.soft(lamps).toBe(true);
});

it('keeps every landmark turn over the 5 m path and restores reflections after Low', async () => {
  const path = 'projects/ride/public/courses/stanleypark.course.json';
  const course = new Course(JSON.parse(readFileSync(path, 'utf8')));
  const textures = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  const coast = await StanleySeawall.load(course, true).finally(() => textures.mockRestore());
  try {
    const eye = new Vector3();
    const ahead = course.place(0);
    const rider = course.place(0);
    let maxOffset = 0;
    for (let m = 0; m <= 6200; m += 0.5) {
      coast.frameView(m, eye, ahead);
      course.place(m, 0, rider);
      const offset =
        (eye.x - rider.x) * Math.cos(rider.heading) - (eye.z - rider.z) * Math.sin(rider.heading);
      maxOffset = Math.max(maxOffset, Math.abs(offset));
    }
    expect.soft(maxOffset).toBeLessThan(2.5);
    const water = coast.materials.BurrardWater;
    const low = water.colorNode;
    coast.setLowDetail(false);
    expect.soft(water.colorNode).not.toBe(low);
    coast.setLowDetail(true);
    expect(water.colorNode).toBe(low);
  } finally {
    coast.dispose();
  }
});
