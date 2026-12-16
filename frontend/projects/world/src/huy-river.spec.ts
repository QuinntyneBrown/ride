/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Mesh, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';
import { HuyRiver } from './huy-river';

const path = 'projects/ride/public/courses/murdehuy';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));

it('puts the second and third chapels on the climbing side of the bend and the church across the road', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const vertex = new Vector3();
  const bounds = [
    { label: 'chapel II on left', at: course.place(2355, -6), radius: 1.3, minimum: 5.5 },
    { label: 'chapel III on bank', at: course.place(4835, -6), radius: 1.3, minimum: 5.5 },
    { label: 'timing panel above road', at: course.place(10855), radius: 2.7, minimum: 7.2 },
    { label: 'bell turret to right', at: course.place(10861, 15.7), radius: 2.5, minimum: 30 },
  ];
  const tops = bounds.map(() => -Infinity);
  scene.traverse((object) => {
    if (!(object instanceof Mesh)) return;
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

it('takes the cabin up and back without carrying the launch with it', () => {
  const river = new HuyRiver(course);
  try {
    river.update(6530, 0);
    const start = river.cabinTravel;
    river.update(6530, 49);
    const high = river.cabinTravel;
    expect(high! - start!).toBeGreaterThan(145);
    const water = river.launchTravel;
    river.update(6560, 49);
    expect(river.cabinTravel).toBe(high);
    expect(river.launchTravel).toBe(water);
    river.update(6530, 50);
    expect(river.cabinTravel).toBeLessThan(high!);
    expect(river.launchTravel).toBeGreaterThan(water!);
    river.update(6530, 98);
    expect(river.cabinTravel).toBeCloseTo(start!, 5);
  } finally {
    river.dispose();
  }
});

it('holds both crossings on pause and restores their positions after leaving the overlook', () => {
  const river = new HuyRiver(course);
  try {
    river.update(6530, 30);
    const { cabinTravel, launchTravel } = river;
    expect(cabinTravel).not.toBeNull();
    expect(launchTravel).not.toBeNull();
    river.update(6530, 30);
    expect(river.cabinTravel).toBe(cabinTravel);
    expect(river.launchTravel).toBe(launchTravel);
    river.update(8800, 72);
    expect(river.visible).toBe(false);
    expect(river.cabinTravel).toBeNull();
    expect(river.launchTravel).toBeNull();
    river.update(6530, 30);
    expect(river.visible).toBe(true);
    expect(river.cabinTravel).toBe(cabinTravel);
    expect(river.launchTravel).toBe(launchTravel);
  } finally {
    river.dispose();
  }
});
