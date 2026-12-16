/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Mesh, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';

it('keeps the towers on opposite sides of the Strade finish and the farm planting outside Siena', async () => {
  const path = 'projects/ride/public/courses/strade';
  const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const tower = course.place(8224, -17.48);
  const belfry = course.place(8302, 50);
  const line = course.place(course.file.lengthMetres);
  const point = new Vector3();
  const nearby = (site: typeof line, radius: number) =>
    Math.hypot(point.x - site.x, point.z - site.z) < radius;
  let mangia = false,
    duomo = false,
    overhead = false;
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh) || !/^(Land|SectorBoards)_/.test(mesh.name)) return;
    const banner = mesh.name.startsWith('SectorBoards');
    const vertices = mesh.geometry.getAttribute('position');
    for (let i = 0; i < vertices.count; i++) {
      point.fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld);
      if (banner) {
        if (point.y > line.y + 4.4 && point.y < line.y + 6 && nearby(line, 5)) overhead = true;
      } else if (point.y > tower.y + 82 && nearby(tower, 8)) mangia = true;
      else if (point.y > belfry.y + 70 && nearby(belfry, 10)) duomo = true;
    }
  });
  expect({ mangia, duomo, overhead }).toEqual({ mangia: true, duomo: true, overhead: true });
  for (const { sites } of course.file.landscape ?? []) {
    expect(Math.max(...sites.filter((_, i) => i % 3 === 0))).toBeLessThan(7352);
  }
});
