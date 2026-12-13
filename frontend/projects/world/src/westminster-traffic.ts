import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { gradeView } from './road-view';
import {
  BoxGeometry,
  Float32BufferAttribute,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  PlaneGeometry,
  SRGBColorSpace,
  RepeatWrapping,
  TextureLoader,
  CylinderGeometry,
  TorusGeometry,
  SphereGeometry,
  InstancedMesh,
  Matrix4,
  Quaternion,
  Vector3,
} from 'three/webgpu';
import type { BufferGeometry, Texture } from 'three/webgpu';
import {
  color,
  mix,
  positionWorld,
  sin,
  smoothstep,
  uniform,
  texture,
  uv as surfaceUV,
} from 'three/tsl';
import type { Course, CoursePlace } from './course';
const place = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });

// Show the clock and the Eye from their approaches. At the west landing
// the clock is overhead and at County Hall the Eye has passed behind us.
const views = [
  [140, 456, -25, 40],
  [315, 456, -25, 51],
  [1210, 1255, -10, 3],
  [2380, 2440, 0, 2],
  [4340, 4584, 95, 60],
  [6120, 6230, -47, 17],
] as const;
export class WestminsterTraffic {
  readonly root = new Group();
  readonly materials: Record<string, MeshBasicMaterial | MeshBasicNodeMaterial>;
  private readonly geometries: BufferGeometry[] = [];
  private readonly paint: (MeshBasicMaterial | MeshBasicNodeMaterial)[] = [];
  private readonly time = uniform(0);
  private readonly point = place();
  private readonly target = place();
  private readonly batches: InstancedMesh[] = [];
  private readonly vehicle = new Group();
  private readonly traffic: {
    layers: InstancedMesh[];
    lane: number;
    speed: number;
    offset: number;
    bus: boolean;
  }[] = [];
  private readonly eye = new Group();
  private readonly spokes: InstancedMesh;
  private readonly capsules: InstancedMesh;
  private readonly capsuleMatrix = new Matrix4();
  private readonly translation = new Vector3();
  private readonly upright = new Quaternion();
  private readonly capsuleSize = new Vector3(4.2, 2.15, 2.65);
  private readonly poses = { busTravel: 0, cabTravel: 0, wheelAngle: 0 };
  static async load(course: Course, low: boolean) {
    const loader = new TextureLoader();
    const result = await Promise.allSettled([
      ...['palace', 'county', 'clock', 'people', 'traffic'].map((k) =>
        loader.loadAsync('courses/westminster-' + k + '.webp'),
      ),
      loader.loadAsync('courses/brickyard-asphalt.webp'),
    ]);
    const maps = result.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    try {
      const e = result.find((r) => r.status === 'rejected');
      if (e) throw e.reason;
      return new WestminsterTraffic(course, maps, low);
    } catch (e) {
      for (const m of maps) m.dispose();
      throw e;
    }
  }
  private constructor(
    private readonly course: Course,
    private readonly maps: Texture[],
    low: boolean,
  ) {
    const [palace, county, clock, people, traffic, asphalt] = maps;
    for (const m of maps) {
      m.flipY = false;
      m.colorSpace = SRGBColorSpace;
      m.anisotropy = low ? 2 : 4;
    }
    const flat = (map: Texture) =>
      new MeshBasicMaterial({ map, alphaTest: 0.49, side: DoubleSide });
    const xz = positionWorld.xz;
    asphalt!.wrapS = asphalt!.wrapT = RepeatWrapping;
    const aggregate = texture(asphalt!, xz.mul(0.22)).g.mul(2.6).clamp();
    // Lantern pairs start at -34 m and repeat every 32 m around the bends.
    const road = surfaceUV();
    const pool = road.x
      .add(34)
      .mul(Math.PI / 16)
      .cos()
      .mul(0.5)
      .add(0.5)
      .pow(3);
    const side = road.y.abs().mul(0.074).add(0.27);
    const surface = (base: number, lit: number) => {
      const m = new MeshBasicNodeMaterial({ side: DoubleSide });
      const glint = sin(xz.x.mul(0.25).add(sin(xz.y.mul(0.88))))
        .mul(0.5)
        .add(0.5)
        .pow(9)
        .mul(
          sin(xz.y.mul(1.27).add(xz.x.mul(0.73)))
            .mul(0.5)
            .add(0.5),
        );
      const wet = color(base).mul(aggregate.mul(0.54).add(0.68));
      const diffuse = mix(wet, color(lit), glint.mul(0.35));
      m.colorNode = mix(
        diffuse,
        color(0xffb568),
        pool.mul(side).mul(aggregate.mul(0.52).add(0.19)),
      );
      return m;
    };
    const paving = new MeshBasicNodeMaterial({ side: DoubleSide });
    const tile = xz.mul(1.35).fract();
    paving.colorNode = mix(
      color(0x686369),
      color(0xaaa49e),
      smoothstep(0.015, 0.045, tile.x.min(tile.y)),
    );
    const water = new MeshBasicNodeMaterial({ side: DoubleSide });
    const ripple = sin(
      xz.y
        .mul(1.2)
        .add(this.time.mul(0.58))
        .add(sin(xz.x.mul(0.41))),
    )
      .mul(0.5)
      .add(0.5);
    water.colorNode = mix(
      color(0x414657),
      color(0xc69876),
      ripple.pow(6).mul(sin(xz.x.mul(0.062)).mul(0.5).add(0.5).pow(4)),
    );
    this.materials = {
      LondonAsphalt: surface(0x4b4b53, 0x9b8477),
      LondonBusLane: surface(0x894b50, 0xbb8d77),
      LondonPaving: paving,
      LondonBanks: new MeshBasicMaterial({ color: 0x787479, side: DoubleSide }),
      WestminsterStone: flat(palace!),
      CountyHall: flat(county!),
      BigBenFace: flat(clock!),
      LondonTourists: flat(people!),
      ThamesWater: water,
    };
    const material = (color: number) => {
      const m = new MeshBasicMaterial({ color });
      this.paint.push(m);
      return m;
    };
    const block = new BoxGeometry(),
      wheel = new CylinderGeometry(1, 1, 1, 10);
    const pearl = material(0xd3c6bd),
      rubber = material(0x302e33),
      red = material(0xb4383e),
      black = material(0x302f34),
      glass = material(0x65717b),
      amber = material(0xffca62),
      tail = material(0xe64c3e);
    this.geometries.push(block, wheel);
    const box = (
      g: Group,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      l: number,
      m: MeshBasicMaterial,
    ) => {
      const mesh = new Mesh(block, m);
      mesh.position.set(x, y, z);
      mesh.scale.set(w, h, l);
      g.add(mesh);
    };
    const skin = flat(traffic!);
    this.paint.push(skin);
    const body = new MeshBasicMaterial({ vertexColors: true });
    const shade = new MeshBasicNodeMaterial({
      color: 0x191622,
      transparent: true,
      depthWrite: false,
    });
    const edge = surfaceUV().sub(0.5).abs();
    shade.opacityNode = edge.x.max(edge.y).smoothstep(0.28, 0.5).oneMinus().mul(0.72);
    this.paint.push(body, shade);
    // Each of the four painted variants has a rigid shell, two printed
    // flanks and a soft contact patch. Bake part transforms once.
    const variants: InstancedMesh[][] = [];
    for (let v = 0; v < 4; v++) {
      const bus = v < 2;
      const g = new Group(),
        length = bus ? 10.5 : 4.7,
        width = bus ? 2.45 : 1.86,
        height = bus ? 4.15 : 1.73;
      const uvMin = (v % 2) * 0.5,
        uvTop = v < 2 ? 0 : 0.5;
      const geo = new PlaneGeometry(length * 1.07, height * 1.08);
      const uv = geo.getAttribute('uv');
      for (let k = 0; k < uv.count; k++) {
        uv.setXY(k, uvMin + uv.getX(k) * 0.5, uvTop + (1 - uv.getY(k)) * 0.5);
      }
      this.geometries.push(geo);
      for (const side of [-1, 1]) {
        const wall = new Mesh(geo, skin);
        wall.rotation.y = (side * Math.PI) / 2;
        wall.position.set(side * width * 0.501, height * 0.52, 0);
        g.add(wall);
        for (const sign of [-1, 1]) {
          const tyre = new Mesh(wheel, rubber);
          tyre.scale.set(height * (bus ? 0.113 : 0.197), 0.23, height * (bus ? 0.113 : 0.197));
          tyre.rotation.z = Math.PI / 2;
          tyre.position.set(
            side * width * 0.45,
            height * (bus ? 0.113 : 0.197),
            sign * length * 0.32,
          );
          g.add(tyre);
        }
      }
      box(g, 0, height * 0.4, 0, width * 0.96, height * 0.51, length * 0.94, bus ? red : black);
      box(
        g,
        0,
        height * 0.75,
        bus ? 0 : 0.2,
        width * 0.89,
        height * 0.36,
        length * (bus ? 0.92 : 0.55),
        glass,
      );
      box(
        g,
        0,
        height * 0.953,
        bus ? 0 : 0.2,
        width * 0.88,
        0.13,
        length * (bus ? 0.91 : 0.48),
        bus ? red : black,
      );
      if (bus) box(g, 0, height * 0.64, 0, width * 0.96, 0.18, length * 0.94, red);
      else box(g, 0, height * 1.04, -0.24, 0.43, 0.16, 0.23, amber);
      for (const x of [-0.35, 0.35]) {
        box(g, x * width, height * 0.32, -length * 0.475, 0.24, 0.15, 0.08, amber);
        box(g, x * width, height * 0.33, length * 0.475, 0.2, 0.15, 0.08, tail);
      }
      const solid: BufferGeometry[] = [],
        panels: BufferGeometry[] = [];
      for (const child of g.children) {
        const part = child as Mesh<BufferGeometry, MeshBasicMaterial>;
        part.updateMatrix();
        const geometry = part.geometry.clone().applyMatrix4(part.matrix);
        if (part.material === skin) panels.push(geometry);
        else {
          const count = geometry.getAttribute('position').count;
          const colors = new Float32Array(count * 3);
          for (let i = 0; i < count; i++) part.material.color.toArray(colors, 3 * i);
          geometry.setAttribute('color', new Float32BufferAttribute(colors, 3));
          solid.push(geometry);
        }
      }
      const patch = new PlaneGeometry(width * 1.46, length * 1.16)
        .rotateX(-Math.PI / 2)
        .translate(0, 0.016, 0);
      const layers = [
        new InstancedMesh(mergeGeometries(solid), body, 6),
        new InstancedMesh(mergeGeometries(panels), skin, 6),
        new InstancedMesh(patch, shade, 6),
      ];
      for (const piece of [...solid, ...panels]) piece.dispose();
      for (const layer of layers) {
        layer.frustumCulled = false;
        this.geometries.push(layer.geometry);
        this.batches.push(layer);
        this.root.add(layer);
      }
      variants.push(layers);
    }
    for (let track = 0; track < 3; track++) {
      for (let j = 0; j < 6; j++) {
        const bus = (j + track) % 3 === 0;
        this.traffic.push({
          layers: variants[(bus ? 0 : 2) + (j % 2)]!,
          lane: [-5.7, 3.7, 7][track]!,
          speed: [6.0, -8.5, -5.4][track]!,
          offset: j * 65 + track * 13 + 18,
          bus,
        });
      }
    }
    // The observation wheel stands over its two raking legs at County Hall.
    const hoop = new TorusGeometry(55, 0.59, 6, 80),
      spoke = new CylinderGeometry(0.074, 0.1, 55, 4);
    this.geometries.push(hoop, spoke);
    this.eye.position.set(-79, 67, 687);
    this.eye.rotation.y = Math.PI / 2;
    this.root.add(this.eye);
    const rim = material(0x8278fc);
    for (const z of [-1.5, 1.5]) {
      const m = new Mesh(hoop, rim);
      m.position.z = z;
      this.eye.add(m);
    }
    const spokes = new InstancedMesh(spoke, pearl, 32);
    this.eye.add(spokes);
    this.spokes = spokes;
    const m = new Group();
    for (let i = 0; i < 32; i++) {
      const angle = (i * Math.PI) / 16;
      m.rotation.z = angle;
      m.position.set(-27.5 * Math.sin(angle), 27.5 * Math.cos(angle), 0);
      m.updateMatrix();
      spokes.setMatrixAt(i, m.matrix);
    }
    const pod = new SphereGeometry(1, 9, 6);
    this.geometries.push(pod);
    this.capsules = new InstancedMesh(pod, material(0xb3afff), 32);
    this.capsules.frustumCulled = false;
    this.root.add(this.capsules);
    this.update(0, 0);
  }
  update(metres: number, t: number) {
    this.time.value = t;
    for (const batch of this.batches) batch.count = 0;
    for (const [i, car] of this.traffic.entries()) {
      // Each vehicle keeps its phase. Reuse it only after it is behind the visibility window.
      const phase = car.offset + car.speed * t;
      const d = phase + 390 * Math.floor((metres - phase + 195) / 390);
      if (d < -65 || d > 6500 || Math.abs(d - metres) >= 178) continue;
      const p = this.course.pavedPlace(
        d,
        car.lane + (car.bus ? 0 : 0.18 * Math.sin(t * 0.28 + i)),
        this.point,
      );
      this.vehicle.position.set(p.x, p.y + (car.lane < 0 ? 0.011 : 0.006), p.z);
      this.vehicle.rotation.set(
        car.speed < 0 ? -p.pitch : p.pitch,
        p.heading + (car.speed < 0 ? Math.PI : 0),
        0,
        'YXZ',
      );
      this.vehicle.updateMatrix();
      for (const layer of car.layers) layer.setMatrixAt(layer.count++, this.vehicle.matrix);
      if (car.bus) this.poses.busTravel = d;
      else this.poses.cabTravel = d;
    }
    for (const batch of this.batches) {
      batch.visible = batch.count > 0;
      if (batch.visible) batch.instanceMatrix.needsUpdate = true;
    }
    this.eye.rotation.z = t * 0.027;
    for (let j = 0; j < 32; j++) {
      const a = (j * Math.PI) / 16 + this.eye.rotation.z;
      this.translation.set(-79, 67 + 55 * Math.sin(a), 687 - 55 * Math.cos(a));
      this.capsules.setMatrixAt(
        j,
        this.capsuleMatrix.compose(this.translation, this.upright, this.capsuleSize),
      );
    }
    this.capsules.instanceMatrix.needsUpdate = true;
    this.poses.wheelAngle = this.eye.rotation.z;
  }
  frameView(metres: number, camera: Vector3, ahead: CoursePlace, reducedMotion: boolean) {
    gradeView(this.course, metres, camera, ahead, reducedMotion, views, this.point, this.target);
  }
  report() {
    return this.poses;
  }
  dispose() {
    this.root.clear();
    this.capsules.dispose();
    this.spokes.dispose();
    for (const batch of this.batches) batch.dispose();
    for (const item of [
      ...this.geometries,
      ...this.maps,
      ...this.paint,
      ...Object.values(this.materials),
    ])
      item.dispose();
  }
}
