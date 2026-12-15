import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { aimAtLandmark } from './road-view';
import {
  BufferGeometry,
  BoxGeometry,
  Color,
  SphereGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MirroredRepeatWrapping,
  PlaneGeometry,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import { positionWorld, sin, vertexColor, uv, smoothstep } from 'three/tsl';
import type { Course, CoursePlace } from './course';
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const views = [
  [80, 109, -7, 3.9],
  [3180, 3298, 197, 20],
  [6830, 6898, 69, 34],
  [9960, 10048, 1, 13],
  [14340, 14404, 70, 50],
  [18860, 18927, 124, 10],
] as const;
function crestGeometry() {
  const vertices: number[] = [],
    idx: number[] = [];
  for (let i = 0; i <= 32; i++) {
    const t = i / 32,
      x = (t - 0.5) * 24,
      v = 0.24 + 0.94 * Math.sin(Math.PI * t) ** 0.6,
      z = 0.7 * Math.sin(t * 11) + 0.22 * Math.cos(t * 29);
    vertices.push(x, 0, z, x, 0.17 + v * 0.14, z + v);
    if (i) {
      const n = i * 2;
      idx.push(n - 2, n - 1, n, n, n - 1, n + 1);
    }
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new Float32BufferAttribute(vertices, 3));
  g.setIndex(idx);
  return g;
}
export class PacificHeadlands {
  readonly root = new Group();
  readonly materials = {
    BywayPavement: new MeshBasicNodeMaterial({ side: DoubleSide }),
    PacificSurf: new MeshBasicMaterial({ side: DoubleSide, vertexColors: true }),
    SitkaSpruce: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.48, color: 0x629478 }),
    ShingleTown: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.35 }),
    BywaySigns: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.35 }),
    CoastBasalt: new MeshBasicMaterial({ side: DoubleSide, color: 0xe5dccb }),
  };
  private readonly p = point();
  private readonly t = point();
  private readonly spruce = new Group();
  private readonly lamp = new Group();
  private readonly breakers = new Group();
  private readonly mist = new Group();
  private readonly tree = new PlaneGeometry(8.8, 14);
  private readonly froth = crestGeometry();
  private readonly glow = new BufferGeometry();
  private readonly rays = new MeshBasicMaterial({
    color: 0xffefba,
    side: DoubleSide,
    transparent: true,
    opacity: 0.24,
    depthWrite: false,
  });
  private readonly white = new MeshBasicMaterial({
    color: 0xf0f3e7,
    side: DoubleSide,
    transparent: true,
    opacity: 0.85,
    depthWrite: false,
  });
  private readonly veil = new PlaneGeometry(190, 17, 1, 1);
  private readonly fogPaint = new MeshBasicNodeMaterial({
    side: DoubleSide,
    color: 0xd9e1df,
    transparent: true,
    opacity: 0.08,
    depthWrite: false,
  });
  private readonly shown = {
    sockBend: null as number | null,
    puffinStroke: null as number | null,
    spruceLean: null as number | null,
    lanternSweep: null as number | null,
    surfTravel: null as number | null,
  };
  private readonly ornament = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
  private readonly solid = new Set<BufferGeometry>();
  private readonly sock = new Group();
  private readonly fabric = Array.from({ length: 8 }, () => new Group());
  private readonly flock = new Group();
  private readonly puffin = new Group();
  private readonly wing = [new Group(), new Group()];
  private readonly tip = [new Group(), new Group()];

  // Bake the local axes into a single coloured mesh for each rigid body.
  // Only the shoulder, wrist and fabric joints need to move independently.
  private part(
    group: Group,
    c: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    roll = 0,
    tilt = 0,
    box = false,
  ) {
    const shape = box ? new BoxGeometry(1, 1, 1) : new SphereGeometry(0.5, 12, 8);
    shape.scale(w, h, d);
    shape.rotateZ(roll);
    shape.rotateX(tilt);
    shape.translate(x, y, z);
    const colour = new Color(c);
    const rgb = [];
    const normal = shape.getAttribute('normal');
    for (let i = 0; i < normal.count; i++) {
      const shade = 0.83 + 0.17 * normal.getY(i) - 0.09 * normal.getX(i);
      rgb.push(colour.r * shade, colour.g * shade, colour.b * shade);
    }
    shape.setAttribute('color', new Float32BufferAttribute(rgb, 3));
    group.add(new Mesh(shape, this.ornament));
  }

  private finish(group: Group) {
    const sections: BufferGeometry[] = [];
    for (const child of [...group.children]) {
      if (!(child instanceof Mesh)) continue;
      sections.push(child.geometry);
      group.remove(child);
    }
    const geometry = mergeGeometries(sections);
    for (const g of sections) g.dispose();
    this.solid.add(geometry);
    group.add(new Mesh(geometry, this.ornament));
  }

  private decorateNorth() {
    const site = this.course.place(94, -6.12, this.p);
    this.sock.position.set(site.x, site.y + 5.46, site.z);
    this.sock.scale.setScalar(1.24);
    this.sock.rotation.y = site.heading + Math.PI / 2 - 1.32;
    let parent = this.sock;
    for (const [i, band] of this.fabric.entries()) {
      const r = 0.84 - 0.069 * i;
      this.part(band, i % 3 === 0 ? 0xdd4024 : 0xff762b, 0.176, 0, 0, 0.61, r, 0.9 * r);
      this.part(band, 0x008693, 0.16, 0.236 * r, 0, 0.59, 0.62 * r, 0.85 * r);
      this.part(band, 0xffe8b7, 0.16, -0.326 * r, 0, 0.55, 0.406 * r, 0.74 * r);
      for (const side of [-1, 1]) {
        if (i === 0) {
          this.part(band, 0xfffcde, 0.174, 0.066, side * 0.361, 0.236, 0.227, 0.071);
          this.part(band, 0x133543, 0.15, 0.068, side * 0.391, 0.116, 0.124, 0.05);
        }
        if (i === 2) this.part(band, 0xf1b127, 0.25, -0.02, side * 0.334, 0.638, 0.2, 0.328, -0.48);
        if (i === 7)
          this.part(band, 0xda3421, 0.436, side * 0.201, 0, 0.927, 0.293, 0.137, side * 0.519);
      }
      if (i > 0) band.position.x = 0.369;
      parent.add(band);
      this.finish(band);
      parent = band;
    }

    const coast = this.course.place(3180, 0, this.p);
    this.flock.position.set(coast.x, 0, coast.z);
    this.flock.rotation.y = coast.heading + Math.PI / 2;
    const bird = this.puffin;
    const ink = 0x20242b,
      orange = 0xf97324;
    this.part(bird, ink, 0, 0, 0, 0.743, 0.36, 0.329);
    this.part(bird, 0x111922, 0.272, 0.145, 0, 0.332, 0.346, 0.3);
    this.part(bird, 0x181d2a, -0.348, 0.036, 0, 0.308, 0.063, 0.23, -0.1);
    this.part(bird, orange, 0.477, 0.125, 0, 0.29, 0.198, 0.097, -0.27);
    this.part(bird, 0xcb380f, 0.488, 0.097, 0, 0.278, 0.067, 0.115, -0.18);
    this.part(bird, 0xc8d4cc, 0.49, 0.043, 0, 0.074, 0.077, 0.358);
    for (const [i, wing] of this.wing.entries()) {
      const side = i ? 1 : -1;
      this.part(bird, 0xfff8df, 0.306, 0.172, 0.097 * side, 0.198, 0.222, 0.14);
      this.part(bird, 0x0c1419, 0.344, 0.204, 0.161 * side, 0.04, 0.044, 0.018);
      this.part(bird, 0xf4c34c, 0.171, 0.236, 0.126 * side, 0.293, 0.051, 0.052, 0.34);
      this.part(bird, orange, -0.274, -0.106, 0.077 * side, 0.163, 0.051, 0.079);
      wing.position.set(0.031, 0.048, 0.109 * side);
      this.part(wing, ink, -0.027, 0, side * 0.188, 0.257, 0.087, 0.462);
      this.part(wing, 0x384049, 0.033, 0.011, side * 0.179, 0.161, 0.066, 0.4);
      const tip = this.tip[i]!;
      tip.position.set(-0.023, 0, side * 0.327);
      this.part(tip, ink, -0.031, 0, side * 0.116, 0.225, 0.062, 0.348);
      for (let n = 0; n < 5; n++)
        this.part(
          tip,
          0x151922,
          -0.116 + n * 0.044,
          0,
          side * (0.178 + 0.019 * n),
          0.071,
          0.034,
          0.298,
        );
      this.finish(wing);
      this.finish(tip);
      wing.add(tip);
      bird.add(wing);
    }
    this.finish(bird);
    bird.scale.setScalar(1.41);
    this.flock.add(bird);
    this.root.add(this.sock, this.flock);
  }

  private north(metres: number, time: number) {
    this.shown.sockBend = null;
    this.shown.puffinStroke = null;
    this.sock.visible = Math.abs(metres - 94) < 183;
    if (this.sock.visible) {
      for (const [i, section] of this.fabric.entries()) {
        const phase = time * 4.4 - 0.74 * i + 0.47 * Math.sin(time * 0.95);
        section.rotation.z = (i === 0 ? -0.22 : 0) + 0.065 * Math.sin(phase);
        section.rotation.y = 0.057 * Math.sin(phase * 0.88);
      }
      this.shown.sockBend = this.fabric[6]!.rotation.z;
    }
    this.flock.visible = Math.abs(metres - 3180) < 221;
    if (this.flock.visible) {
      const angle = (time - 30) * 0.287,
        beat = time * 24.3;
      this.puffin.position.set(
        16 + 39 * Math.sin(angle),
        18.42 + 1.2 * Math.sin(angle * 2) - 0.045 * Math.sin(beat),
        35 - 23 * Math.cos(angle),
      );
      this.puffin.rotation.y = -Math.atan2(23 * Math.sin(angle), 39 * Math.cos(angle));
      this.puffin.rotation.x = 0.07 + 0.177 * Math.sin(angle) ** 2;
      for (const [i, wing] of this.wing.entries()) {
        const side = i ? -1 : 1;
        wing.rotation.x = side * 0.82 * Math.sin(beat);
        this.tip[i]!.rotation.x = side * 0.403 * Math.sin(beat - 0.941);
      }
      this.shown.puffinStroke = this.wing[0]!.rotation.x;
    }
  }

  static async load(course: Course) {
    const res = await Promise.allSettled(
      ['spruce', 'shingles', 'signs', 'basalt', 'surf'].map((key) =>
        new TextureLoader().loadAsync('courses/oregon-' + key + '.webp'),
      ),
    );
    const textures = res.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : [])),
      fail = res.find((r) => r.status === 'rejected');
    if (fail) {
      for (const t of textures) t.dispose();
      throw fail.reason;
    }
    return new PacificHeadlands(course, textures);
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    for (const t of textures) {
      t.flipY = false;
      t.colorSpace = SRGBColorSpace;
    }
    this.fogPaint.opacityNode = smoothstep(0, 0.18, uv().x)
      .mul(smoothstep(0, 0.18, uv().x.oneMinus()))
      .mul(sin(uv().y.mul(Math.PI)))
      .mul(0.1);
    const [spruce, houses, signs, rock, surf] = textures;
    this.materials.SitkaSpruce.map = spruce!;
    this.materials.ShingleTown.map = houses!;
    this.materials.BywaySigns.map = signs!;
    for (const t of [rock!, surf!]) t.wrapS = t.wrapT = MirroredRepeatWrapping;
    this.materials.CoastBasalt.map = rock!;
    this.materials.PacificSurf.map = surf!;
    this.materials.BywayPavement.colorNode = vertexColor().rgb.mul(
      sin(positionWorld.x.mul(61).add(positionWorld.z.mul(78)))
        .mul(0.042)
        .add(0.94),
    );
    const treeUv = this.tree.attributes['uv']!;
    for (let i = 0; i < treeUv.count; i++)
      treeUv.setXY(i, 0.5 + 0.5 * treeUv.getX(i), 1 - treeUv.getY(i));
    for (const angle of [0.33, 1.84]) {
      const m = new Mesh(this.tree, this.materials.SitkaSpruce);
      m.rotation.y = angle;
      m.position.y = 6.83;
      this.spruce.add(m);
    }
    const treeAt = course.place(118, 9.66, this.p);
    this.spruce.position.set(treeAt.x, treeAt.y, treeAt.z);
    const tower = course.place(14404, 70, this.p);
    this.lamp.position.set(tower.x, 42 + 17.9 * 0.93, tower.z);
    this.glow.setAttribute(
      'position',
      new Float32BufferAttribute([0, 0, 0, 42, -1.3, -2.3, 42, 0.7, 2.3], 3),
    );
    for (const yaw of [0, Math.PI]) {
      const m = new Mesh(this.glow, this.rays);
      m.rotation.y = yaw;
      this.lamp.add(m);
    }
    for (let i = 0; i < 11; i++) {
      const m = new Mesh(this.froth, this.white);
      m.rotation.y = 0.31 * Math.sin(i * 2.7);
      this.breakers.add(m);
    }
    for (let i = 0; i < 3; i++) {
      const m = new Mesh(this.veil, this.fogPaint);
      m.rotation.y = 0.35 + i * 0.21;
      this.mist.add(m);
    }
    this.decorateNorth();
    this.root.add(this.spruce, this.lamp, this.breakers, this.mist);
  }
  update(metres: number, time: number) {
    this.north(metres, time);
    this.spruce.visible = Math.abs(metres - 110) < 190;
    this.shown.spruceLean = null;
    if (this.spruce.visible) {
      this.spruce.rotation.z = 0.035 + 0.047 * Math.sin(time * 1.28);
      this.shown.spruceLean = this.spruce.rotation.z;
    }
    this.lamp.visible = Math.abs(metres - 14404) < 270;
    this.shown.lanternSweep = null;
    if (this.lamp.visible) {
      this.lamp.rotation.y = time * 0.67;
      this.shown.lanternSweep = this.lamp.rotation.y;
    }
    const d =
      Math.abs(metres - 3276) < 260
        ? 3276
        : Math.abs(metres - 14404) < 255
          ? 14404
          : Math.abs(metres - 18927) < 270
            ? 18927
            : null;
    this.breakers.visible = this.mist.visible = d !== null;
    this.shown.surfTravel = null;
    if (d !== null) {
      const site = this.course.place(d, d === 3276 ? 190 : d === 14404 ? 118 : 129, this.p);
      this.breakers.position.set(site.x, 0.2, site.z);
      this.breakers.rotation.y = site.heading + Math.PI / 2;
      this.mist.position.set(site.x, 4, site.z);
      for (const [i, m] of this.breakers.children.entries()) {
        const phase = time * 0.68 + i * 0.72;
        m.position.set(
          ((i % 4) - 1.5) * 23 + 1.6 * Math.cos(phase),
          0.12 * Math.sin(phase),
          (Math.floor(i / 4) - 1) * 12 + 2.8 * Math.sin(phase),
        );
        m.scale.set(1 + 0.16 * Math.cos(phase), 1, 1 + 0.36 * Math.sin(phase));
      }
      for (const [i, m] of this.mist.children.entries())
        m.position.set(60 + i * 70 + 3.5 * Math.sin(time * 0.14 + i), i * 2.4, -107 - i * 22);
      this.shown.surfTravel = this.breakers.children[0]!.position.z;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    // Track the weather side of the route, easing out before a nearby
    // target crosses the road normal. A fixed anchor can turn through
    // almost 180° when the rider passes it.
    for (const [station, anchor, lane, top] of views) {
      const delta = metres - station;
      const span = station === 80 ? 82 : station === 9960 ? 98 : 144;
      const u = Math.min(1, Math.abs(delta) / span);
      if (u === 1) continue;
      const weight = 1 - u * u * (3 - 2 * u);
      const follow = station === 80 || station === 9960;
      const rider = this.course.place(metres, 0, this.p);
      const target = this.course.place(anchor + delta * (follow ? 1 : 0.32), lane, this.t);
      const rise = follow ? top : top - target.y;
      aimAtLandmark(camera, ahead, rider, target, weight, rise, follow ? 2.48 : 2.78, 6.9, 12);
      break;
    }
  }
  report() {
    return this.shown;
  }
  dispose() {
    this.root.clear();
    for (const item of [
      ...this.solid,
      this.ornament,
      this.tree,
      this.froth,
      this.glow,
      this.rays,
      this.white,
      this.veil,
      this.fogPaint,
      ...Object.values(this.materials),
      ...this.textures,
    ])
      item.dispose();
  }
}
