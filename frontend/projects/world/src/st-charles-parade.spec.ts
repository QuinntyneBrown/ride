/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import {
  DoubleSide,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshLambertMaterial,
  Raycaster,
  Texture,
  TextureLoader,
  Vector3,
} from 'three/webgpu';
import { beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { perleyThomas } from './perley-thomas';
import { StCharlesParade } from './st-charles-parade';
import { StCharlesPlayers } from './st-charles-players';

const path = 'projects/ride/public/courses/mardigras';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
const tracks: Mesh[] = [];
const city: Mesh[] = [];

beforeAll(async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh)) return;
    for (const material of [mesh.material].flat()) material.side = DoubleSide;
    if (mesh.name.startsWith('ParadeAvenue')) tracks.push(mesh);
    if (mesh.name.startsWith('Civic')) city.push(mesh);
  });
  expect(tracks.length).toBeGreaterThan(0);
});

function height(meshes: Mesh[], metres: number, lane: number) {
  const here = new Vector3().copy(course.place(metres, lane));
  here.y += 60;
  const hit = new Raycaster(here, new Vector3(0, -1, 0), 0, 61).intersectObjects(meshes, false)[0];
  if (!hit) throw new Error('Missing surface at ' + [metres, lane]);
  return 60 - hit.distance;
}

it('keeps both pairs of rails proud of the bed and off the riding surface', () => {
  for (const metres of [80, 324, 1559]) {
    expect(height(tracks, metres, 3.1)).toBeCloseTo(0, 2);
    for (const centre of [6.6, 10.1]) {
      const bed = height(tracks, metres, centre);
      for (const side of [-1, 1]) {
        const rail = height(tracks, metres, centre + side * 0.794);
        expect.soft(rail - bed).toBeGreaterThan(0.012);
        expect.soft(rail).toBeCloseTo(0.11, 2);
      }
    }
  }
});

it('keeps the Harmony Circle column above its plinth and the Hall portico above its stairs', () => {
  expect(height(city, 7050, 40)).toBeGreaterThan(23);
  expect(height(city, 7050, 30)).toBeLessThan(5);
  expect(height(city, 7500, -27)).toBeGreaterThan(12);
  expect(height(city, 7500, -13)).toBeLessThan(6);
});

it('fits a full-length Perley Thomas body and reaches the contact wire', () => {
  const paint = new MeshLambertMaterial();
  const car = perleyThomas(paint);
  try {
    car.geometry.computeBoundingBox();
    const bounds = car.geometry.boundingBox!;
    const size = bounds.getSize(new Vector3());
    expect(size.z).toBeCloseTo(14.53, 1);
    expect(size.x).toBeLessThan(2.8);
    expect(size.x).toBeGreaterThan(2.5);
    expect(bounds.min.y).toBeCloseTo(0, 2);
    expect(bounds.max.y + 0.11).toBeCloseTo(5.7, 1);
  } finally {
    car.geometry.dispose();
    paint.dispose();
  }
});

it('keeps every fixture clear of the streetcar and parade lanes', () => {
  let sites = 0;
  let bad = 0;
  for (const group of course.file.landscape ?? []) {
    for (let i = 0; i < group.sites.length; i += 3) {
      sites++;
      const lane = group.sites[i + 1]!;
      if (lane < 0 ? lane > -8 : lane < 3.75 || (lane > 4.55 && lane < 12.1)) bad++;
    }
  }
  expect(sites).toBeGreaterThan(0);
  expect(bad).toBe(0);
});

it('prepares the uniform colours before shader compilation and keeps the performers beside the rider', () => {
  const players = new StCharlesPlayers();
  const matrix = new Matrix4();
  const part = new Vector3();
  try {
    const batches = players.children.filter((m): m is InstancedMesh => m instanceof InstancedMesh);
    expect(batches.length).toBeGreaterThan(0);
    for (const batch of batches) expect(batch.instanceColor).not.toBeNull();
    for (const metres of [3180, 6240]) {
      const rider = course.place(metres);
      let closest = Infinity;
      let farthest = -Infinity;
      for (const time of [0, 4.6, 13.9, 30]) {
        players.update(course, metres, time);
        for (const batch of batches) {
          expect(batch.count).toBeLessThanOrEqual(batch.instanceMatrix.count);
          for (let i = 0; i < batch.count; i++) {
            batch.getMatrixAt(i, matrix);
            part.setFromMatrixPosition(matrix);
            const left =
              (rider.x - part.x) * Math.cos(rider.heading) -
              (rider.z - part.z) * Math.sin(rider.heading);
            closest = Math.min(closest, left);
            farthest = Math.max(farthest, left);
          }
        }
      }
      expect(closest).toBeGreaterThan(3.75);
      expect(farthest).toBeLessThan(7.7);
    }
  } finally {
    players.release();
  }
});

it('replays the visible poses after a seek and retires the car before the procession', async () => {
  const textures = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  const parade = await StCharlesParade.load(course).finally(() => textures.mockRestore());
  try {
    const pose = (m: number, t: number) => {
      parade.update(m, t);
      return { ...parade.report() };
    };
    expect(pose(80, 30).streetcarStation).toBeCloseTo(94, 1);
    for (const m of [3180, 4740, 6240, 7960]) {
      const start = pose(m, 30);
      expect(start.streetcarStation).toBeNull();
      expect(pose(m, 30)).toEqual(start);
      expect(pose(m, 30.17)).not.toEqual(start);
      pose(0, 0);
      expect(pose(m, 30)).toEqual(start);
    }
    expect(pose(0, 0).beadHeight).toBeNull();
    expect(pose(0, 0).marchStride).toBeNull();
  } finally {
    parade.dispose();
  }
});
