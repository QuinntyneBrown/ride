import {
  BufferGeometry,
  CanvasTexture,
  Color,
  Float32BufferAttribute,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  PlaneGeometry,
  type Material,
} from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { SceneStreet, StreetFactory } from './world-kit';
import { loadScenicModels, streetPlantings, type StreetPlanting } from './world-street-models';

const SECTION = 24;
const LOOP = 360;
const DRAW_AHEAD = 160;
const MARCH_METRES_PER_SECOND = 0.6;

/** The authored blocks have local origins on the road centre at the start of each section. */
export async function loadTabletCaribana(): Promise<StreetFactory> {
  const loader = new GLTFLoader();
  const [asset, boulevard, models] = await Promise.all([
    loader.loadAsync('worlds/caribana/caribana-tablet.glb'),
    loader.loadAsync('worlds/caribana/boulevard.glb'),
    loadScenicModels(['festival', 'planter', 'oak', 'hydrangea']),
  ]);
  return (track, disposables): SceneStreet => {
    const group = new Group();
    const gardens = paradeGardens(group, models);
    disposables.push(gardens);
    // One feathered contact patch on the same plane as the tyres, independent of bike lean.
    const canvas = document.createElement('canvas');
    canvas.width = 64;
    canvas.height = 128;
    const ctx = canvas.getContext('2d')!;
    ctx.scale(32, 64);
    ctx.translate(1, 1);
    const shade = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    shade.addColorStop(0, 'rgba(0,0,0,0.64)');
    shade.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = shade;
    ctx.fillRect(-1, -1, 2, 2);
    const patch = new Mesh(
      new PlaneGeometry(1.05, 2.45).rotateX(-Math.PI / 2),
      new MeshBasicMaterial({
        map: track(new CanvasTexture(canvas)),
        transparent: true,
        depthWrite: false,
      }),
    );
    group.add(patch);
    disposables.push(patch.geometry, patch.material);
    const deck = { height: 0, pitch: 0 };
    const backdrop: Mesh[] = [];
    const sections: { mesh: Mesh; start: number; marching: boolean }[] = [];
    // Share one mesh across the loop. Its lane paint and rail banners follow each
    // asphalt section’s shear and culling, never the independent march.
    const strip = boulevard.scene.children[0] as Mesh;
    const paints = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
    disposables.push(strip.geometry, paints, ...[strip.material].flat());
    const marker = new Mesh(strip.geometry, paints);
    for (let start = 0; start < LOOP; start += SECTION) {
      const mesh = start === 0 ? marker : marker.clone();
      group.add(mesh);
      sections.push({ mesh, start, marching: false });
    }
    let march = 0;
    const materials = new Set<Material>();
    for (const part of asset.scene.children) {
      const mesh = part as Mesh;
      if (!mesh.isMesh) continue;
      // Unlit GLB meshes omit normals, but the Low outline pass reads them.
      if (!mesh.geometry.hasAttribute('normal')) mesh.geometry.computeVertexNormals();
      const placed = mesh.clone();
      group.add(placed);
      disposables.push(mesh.geometry);
      for (const material of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
        materials.add(material);
      }
      if (mesh.name === 'Toronto_skyline') {
        // RoadBend attaches its vertex shader to materials. Give the skyline its own copy.
        placed.material = (mesh.material as Material).clone();
        disposables.push(placed.material);
        backdrop.push(placed);
      } else {
        sections.push({
          mesh: placed,
          start: -mesh.position.z,
          marching: mesh.name.startsWith('Mas_'),
        });
      }
    }
    for (const material of materials) {
      const map = (material as Material & { map?: { dispose(): void } }).map;
      if (map) disposables.push(map);
    }
    disposables.push(...materials);
    const band = group.getObjectByName('Mas_00');
    const kerb = group.getObjectByName('Art_00');
    return {
      get laneMarkMetres() {
        return -marker.position.z;
      },
      get paradeMetres() {
        return band && kerb ? (kerb.position.z - band.position.z + LOOP) % LOOP : undefined;
      },
      group,
      deck,
      backdrop,
      build() {
        // The GLB already contains the built street.
      },
      lay() {
        // place() aligns each section to the grade.
      },
      setTime(seconds) {
        march = (seconds * MARCH_METRES_PER_SECOND) % LOOP;
      },
      place(distance, heightAt) {
        gardens.place(distance, heightAt);
        for (const section of sections) {
          const start = section.start + (section.marching ? march : 0);
          const ahead = ((((start - distance + 48) % LOOP) + LOOP) % LOOP) - 48;
          const mesh = section.mesh;
          mesh.visible = ahead >= -48 && ahead < DRAW_AHEAD;
          if (!mesh.visible) continue;
          const height = heightAt(ahead);
          const rise = heightAt(ahead + SECTION) - height;
          mesh.position.set(0, height, -ahead);
          if (mesh.name.startsWith('Asphalt_') && ahead <= 0 && ahead > -SECTION) {
            // The authored 24 m strip sits 35 mm above the terrain. Interpolate on its
            // actual chord so the rear wheel cannot sink into a crest.
            deck.height = height - (ahead * rise) / SECTION + 0.035;
            deck.pitch = Math.atan(rise / SECTION);
            patch.position.y = deck.height + 0.005;
            patch.rotation.x = deck.pitch;
          }
          // Shear the section to grade so neighbouring end points meet on every frame.
          mesh.matrixAutoUpdate = false;
          mesh.matrix.makeShear(0, 0, 0, 0, 0, -rise / SECTION);
          mesh.matrix.setPosition(mesh.position);
          mesh.matrixWorldNeedsUpdate = true;
        }
      },
    };
  };
}

const POLE = 7.65;
const FESTIVAL_SCALE = 1.8;

/** The strings hang from pairs of festival poles, clear of the moving floats. */
function pennants() {
  const xyz: number[] = [],
    rgb: number[] = [];
  const ink = new Color();
  const colours = [0xffb617, 0x08b3b3, 0xe72b5b, 0xff6c24, 0x873bbc];
  const point = (t: number, drop: number, hex: number, shade = 1) => {
    xyz.push((2 * t - 1) * POLE, FESTIVAL_SCALE * 3.84 - 3.8 * t * (1 - t) - drop, -drop * 0.42);
    ink.setHex(hex).multiplyScalar(shade);
    rgb.push(ink.r, ink.g, ink.b);
  };
  const count = 27;
  for (let i = 0; i < count; i++) {
    const a = i / count,
      b = (i + 1) / count;
    const cord = 0x66573b;
    point(a, 0, cord);
    point(b, 0, cord);
    point(b, 0.035, cord);
    point(b, 0.035, cord);
    point(a, 0.035, cord);
    point(a, 0, cord);
    const hex = colours[i % colours.length]!;
    point(a + 0.002, 0.01, hex);
    point(b - 0.002, 0.01, hex, 1.4);
    point((a + b) / 2 + 0.004 * Math.sin(i), 0.63, hex, 0.72);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(xyz, 3));
  geometry.setAttribute('color', new Float32BufferAttribute(rgb, 3));
  geometry.computeVertexNormals();
  return geometry;
}

export function paradeGardens(group: Group, models: Map<string, BufferGeometry>) {
  const sites: StreetPlanting[] = [];
  if (models.has('festival')) models.set('pennants', pennants());
  for (let start = 0; start < LOOP; start += SECTION) {
    const index = start / SECTION;
    const offset = start + 10;
    const arch = index % 2 === 0;
    if (arch) sites.push({ name: 'pennants', offset, x: 0, y: 0.15 });
    for (const side of [-1, 1]) {
      sites.push({
        name: 'festival',
        offset,
        x: side * POLE,
        y: 0.15,
        scale: arch ? FESTIVAL_SCALE : 1.23,
      });
      for (const shift of [-3.5, 6.8]) {
        sites.push({ name: 'planter', offset: offset + shift, x: side * 7.64, y: 0.15 });
      }
      // The sidewalk ends at 12.2 m, with the lawn 5 cm lower on both verges.
      for (let k = 0; k < 3; k++) {
        sites.push({
          name: 'hydrangea',
          offset: start + 4 + k * 3,
          x: side * 12.92,
          y: 0.1,
          scale: 1.1 + 0.24 * Math.cos(index * 5 + k + side),
        });
      }
      sites.push({
        name: 'oak',
        offset: start + 13 + side * 4,
        x: side * 16.2,
        y: 0.1,
        scale: 1.22 + 0.23 * Math.sin(index * 2 + side),
        yaw: index * 2.41,
      });
    }
  }
  return streetPlantings(group, models, sites, LOOP, SECTION);
}
