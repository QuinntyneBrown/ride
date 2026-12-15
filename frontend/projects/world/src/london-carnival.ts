import { landmarkView } from './road-view';
import {
  BoxGeometry,
  BufferAttribute,
  CircleGeometry,
  CylinderGeometry,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  MirroredRepeatWrapping,
  PlaneGeometry,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  type BufferGeometry,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Course, CoursePlace } from './course';
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const stops = [
  [80, -11.1, 3.13, 0.41],
  [1040, -3.69, 1.95, 0.165],
  [2130, -4.85, 2.39, 0.38],
  [3090, 1.27, 2.25, 0.36],
  [4370, -2.9, 2.79, 0.42],
  [5610, -5.56, 2.03, 0.28],
] as const;

function joint(parent: Group, x: number, y: number, z: number) {
  const group = new Group();
  group.position.set(x, y, z);
  parent.add(group);
  return group;
}

// The ridge stands proud of the vanes, and the taper curls away from the dancer.
// All the quills in both fans share this profile.
function plume() {
  const geometry = new PlaneGeometry(1, 1, 2, 16);
  const p = geometry.getAttribute('position');
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) * 2,
      t = p.getY(i) + 0.5;
    const spread = Math.pow(Math.max(0.003, Math.sin(t * Math.PI)), 0.66);
    const fringe = Math.floor(i / 3) % 3 === 0 ? 0.76 : 1;
    p.setXYZ(i, u * spread * fringe, t, (1 - Math.abs(u)) * 0.042 * spread - 0.23 * t * t);
  }
  geometry.computeVertexNormals();
  return geometry;
}
export class LondonCarnival {
  readonly root = new Group();
  readonly materials = {
    GroveTarmac: new MeshBasicMaterial({ side: DoubleSide, vertexColors: true }),
    GroveTerraces: new MeshBasicMaterial({ side: DoubleSide }),
    CarnivalPavements: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.45 }),
    LondonMas: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.4 }),
    PlaneTrees: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.45 }),
    CaribbeanFlags: new MeshBasicMaterial({ side: DoubleSide }),
    BassBins: new MeshBasicMaterial({ side: DoubleSide }),
  };
  private readonly p = point();
  private readonly t = point();
  private readonly float = new Group();
  private readonly dancers = new Group();
  private readonly smoke = new Group();
  private readonly arms: Group[] = [];
  private readonly cube = new BoxGeometry(1, 1, 1);
  private readonly sphere = new SphereGeometry(1, 12, 8);
  private readonly wheel = new CylinderGeometry(1, 1, 1, 16);
  private readonly bowl = new SphereGeometry(1, 18, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2);
  private readonly dyes = new Map<number, MeshLambertMaterial>();
  private readonly flag = new Group();
  private readonly cloth = new PlaneGeometry(2.98, 1.52, 24, 5);
  private readonly costume = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
  private readonly parts: BufferGeometry[] = [];
  private readonly feather = plume();
  private readonly disc = new CircleGeometry(1, 18).rotateX(-Math.PI / 2);
  private readonly shade = new MeshBasicMaterial({
    color: 0x151120,
    transparent: true,
    opacity: 0.41,
    depthWrite: false,
  });
  private readonly rightFoot = new Group();
  private readonly leftFoot = new Group();
  private readonly shoulders = joint(this.dancers, 0, 0.89, 0);
  private readonly fan = joint(this.shoulders, 0, 0.43, -0.207);
  private readonly upperLegs: Group[] = [];
  private readonly lowerLegs: Group[] = [];
  private readonly sleeves: Group[] = [];

  private readonly vapour = new MeshBasicMaterial({
    color: 0xc3b9a7,
    transparent: true,
    opacity: 0.22,
    depthWrite: false,
  });
  private readonly shown = {
    flagFold: null as number | null,
    plumeTilt: null as number | null,
    masStep: null as number | null,
    panTravel: null as number | null,
    smokeRise: null as number | null,
  };
  static async load(course: Course) {
    const res = await Promise.allSettled(
      ['road', 'terraces', 'crowd', 'mas', 'tree', 'flags', 'amps'].map((key) =>
        new TextureLoader().loadAsync('courses/nottinghill-' + key + '.webp'),
      ),
    );
    const maps = res.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : [])),
      error = res.find((r) => r.status === 'rejected');
    if (error) {
      for (const map of maps) map.dispose();
      throw error.reason;
    }
    return new LondonCarnival(course, maps);
  }
  private part(
    parent: Group,
    geometry: BufferGeometry,
    c: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    l: number,
  ) {
    let mat = this.dyes.get(c);
    if (!mat) {
      mat = new MeshLambertMaterial({ color: c, side: DoubleSide });
      this.dyes.set(c, mat);
    }
    const mesh = new Mesh(geometry, mat);
    mesh.position.set(x, y, z);
    mesh.scale.set(w, h, l);
    parent.add(mesh);
    return mesh;
  }
  private stand(group: Group, d: number, offset: number) {
    const p = this.course.pavedPlace(d, offset, this.p);
    group.position.set(p.x, p.y, p.z);
    group.rotation.set(p.pitch, p.heading, 0, 'YXZ');
  }
  // Consolidate the rigid parts of each joint once. A headdress with many
  // individually coloured feathers costs one draw call when the dancer moves.
  private batch(parent: Group) {
    const parts: BufferGeometry[] = [];
    for (const object of [...parent.children]) {
      if (object instanceof Group) this.batch(object);
      if (!(object instanceof Mesh) || !(object.material instanceof MeshLambertMaterial)) continue;
      object.updateMatrix();
      const geometry: BufferGeometry = object.geometry.clone().applyMatrix4(object.matrix);
      const colours = new Float32Array(3 * geometry.getAttribute('position').count);
      for (let j = 0; j < colours.length; j += 3) object.material.color.toArray(colours, j);
      geometry.setAttribute('color', new BufferAttribute(colours, 3));
      parts.push(geometry);
      object.removeFromParent();
    }
    if (!parts.length) return;
    const merged = mergeGeometries(parts);
    this.parts.push(merged);
    parent.add(new Mesh(merged, this.costume));
    for (const geo of parts) geo.dispose();
  }
  private shadow(parent: Group, x: number, z: number, width: number, depth: number) {
    const shadow = new Mesh(this.disc, this.shade);
    shadow.position.set(x, 0.012, z);
    shadow.scale.set(width, 1, depth);
    parent.add(shadow);
  }
  private colours() {
    this.stand(this.flag, 89, -8.47);
    const holder = this.flag;
    this.part(holder, this.wheel, 0x232934, 0, 2.98, 0, 0.055, 5.96, 0.055);
    this.part(holder, this.sphere, 0xf4bb52, 0, 5.99, 0, 0.092, 0.11, 0.092);
    for (const y of [4.23, 5.74])
      this.part(holder, this.wheel, 0xc7c3b2, 0, y, 0, 0.081, 0.06, 0.081);
    // Reuse the middle cell of the flag atlas. Keep the hoist pinned.
    const uv = this.cloth.getAttribute('uv');
    for (let i = 0; i < uv.count; i++)
      uv.setXY(i, (1.006 + 0.988 * uv.getX(i)) / 3, 1 - uv.getY(i));
    const flag = new Mesh(this.cloth, this.materials.CaribbeanFlags);
    flag.position.set(1.49, 4.985, 0);
    holder.add(flag);
    this.batch(holder);
  }
  private face(parent: Group, y: number, skin: number) {
    const hair = 0x241725;
    this.part(parent, this.sphere, skin, 0, y - 0.16, 0, 0.082, 0.13, 0.081);
    this.part(parent, this.sphere, skin, 0, y, 0.015, 0.139, 0.171, 0.142);
    this.part(parent, this.sphere, hair, 0, y + 0.092, -0.03, 0.156, 0.113, 0.151);
    this.part(parent, this.sphere, skin, 0, y - 0.02, 0.15, 0.032, 0.038, 0.026);
    this.part(parent, this.sphere, 0x691e26, 0, y - 0.076, 0.14, 0.053, 0.017, 0.012);
    this.part(parent, this.sphere, 0xffebcc, 0, y - 0.072, 0.15, 0.034, 0.008, 0.006);
    for (const side of [-1, 1]) {
      this.part(parent, this.sphere, skin, 0.135 * side, y - 0.017, 0, 0.025, 0.047, 0.026);
      this.part(parent, this.sphere, 0x291f26, 0.056 * side, y + 0.021, 0.144, 0.021, 0.012, 0.012);
      this.part(
        parent,
        this.sphere,
        hair,
        0.055 * side,
        y + 0.054,
        0.14,
        0.036,
        0.008,
        0.009,
      ).rotation.z = -0.16 * side;
    }
  }
  private masBand() {
    const dancer = this.dancers,
      bodice = this.shoulders,
      gold = 0xffb420,
      mint = 0x56fbdb,
      blue = 0x0872a4,
      teal = 0x0ab5af,
      skin = 0x9a5138;
    this.stand(dancer, 1042.62, -4.53);
    dancer.rotateY(0.78);
    this.shadow(dancer, -0.22, -0.21, 0.94, 0.41);
    this.face(bodice, 0.75, skin);
    this.part(bodice, this.sphere, teal, 0, 0.296, 0, 0.193, 0.323, 0.148);
    this.part(bodice, this.sphere, 0x583079, 0, 0.014, 0, 0.218, 0.157, 0.142);
    this.part(bodice, this.wheel, gold, 0, 0.113, 0, 0.194, 0.082, 0.149);
    this.part(bodice, this.sphere, gold, 0, 0.467, 0, 0.234, 0.108, 0.161);
    this.part(bodice, this.sphere, blue, 0, 0.414, 0.147, 0.053, 0.074, 0.026);
    this.part(bodice, this.wheel, gold, 0, 0.836, 0.008, 0.161, 0.055, 0.164);
    for (let i = -4; i <= 4; i++) {
      const crown = this.part(
        bodice,
        this.feather,
        i % 2 ? mint : teal,
        0.034 * i,
        0.848,
        0.059,
        0.05,
        0.39 - 0.044 * Math.abs(i),
        0.6,
      );
      crown.rotation.z = -i * 0.167;
      this.part(
        bodice,
        this.sphere,
        i % 2 ? blue : mint,
        i * 0.029,
        0.837,
        0.169 - 0.004 * i * i,
        0.018,
        0.029,
        0.016,
      );
    }
    for (const s of [-1, 1]) {
      this.part(bodice, this.sphere, gold, s * 0.145, 0.665, 0.015, 0.021, 0.044, 0.018);
      for (let j = 0; j < 4; j++)
        this.part(
          bodice,
          this.sphere,
          0x26152b,
          s * 0.145,
          0.747 - j * 0.061,
          -0.094,
          0.057,
          0.071,
          0.054,
        );
      for (let j = 0; j < 6; j++) {
        this.part(
          bodice,
          this.sphere,
          j % 2 ? 0xffffca : gold,
          s * (0.035 + j * 0.025),
          0.248 + j * 0.026,
          0.148 - j * 0.005,
          0.023,
          0.024,
          0.024,
        );
      }
      for (let j = 0; j < 11; j++) {
        const angle = 0.158 + 0.166 * j,
          height = 1.97 - 0.087 * j;
        const quill = this.part(
          this.fan,
          this.feather,
          [blue, teal, 0x2788ce, 0x10dece][j % 4]!,
          s * 0.161,
          0.012,
          -0.125 + 0.008 * j,
          0.235,
          height,
          1.3,
        );
        quill.rotation.z = -s * angle;
        const eye = this.part(
          this.fan,
          this.feather,
          j % 3 ? mint : gold,
          s * 0.161,
          0.012,
          -0.057 + 0.008 * j,
          0.091,
          height * 0.86,
          1.02,
        );
        eye.rotation.z = -s * angle;
        const cover = this.part(
          this.fan,
          this.feather,
          j % 2 ? gold : 0xff6539,
          s * 0.201,
          0.033,
          0.037 + 0.008 * j,
          0.098,
          height * 0.56,
          0.51,
        );
        cover.rotation.z = -s * (angle + 0.084);
      }
      const arm = joint(bodice, s * 0.206, 0.464, 0);
      this.sleeves.push(arm);
      this.part(arm, this.sphere, gold, s * 0.022, 0, 0, 0.099, 0.09, 0.101);
      this.part(arm, this.sphere, skin, s * 0.157, -0.029, 0, 0.175, 0.066, 0.069).rotation.z =
        -s * 0.21;
      this.part(arm, this.sphere, skin, s * 0.389, 0.019, 0.08, 0.058, 0.064, 0.168).rotation.set(
        -0.66,
        s * 0.95,
        0,
        'YXZ',
      );
      this.part(arm, this.sphere, gold, s * 0.474, 0.104, 0.146, 0.069, 0.065, 0.064);
      this.part(arm, this.sphere, skin, s * 0.526, 0.14, 0.173, 0.067, 0.08, 0.048).rotation.z =
        -s * 0.6;
      const thigh = joint(dancer, s * 0.116, 0.88, 0),
        shin = joint(thigh, 0, -0.418, 0);
      this.upperLegs.push(thigh);
      this.lowerLegs.push(shin);
      this.part(thigh, this.sphere, skin, 0, -0.237, 0, 0.095, 0.231, 0.089);
      this.part(thigh, this.wheel, 0x583079, 0, -0.114, 0, 0.103, 0.232, 0.115);
      this.part(thigh, this.wheel, gold, 0, -0.215, 0, 0.108, 0.035, 0.12);
      this.part(shin, this.sphere, skin, 0, -0.186, 0, 0.074, 0.236, 0.077);
      this.part(shin, this.wheel, teal, 0, -0.307, 0, 0.068, 0.182, 0.066);
      this.part(shin, this.wheel, gold, 0, -0.247, 0, 0.076, 0.04, 0.077);
      const foot = s === 1 ? this.rightFoot : this.leftFoot;
      dancer.add(foot);
      this.part(foot, this.sphere, gold, 0, 0.078, 0.065, 0.09, 0.075, 0.16);
      this.part(foot, this.cube, 0xf8f2dd, 0, 0.023, 0.059, 0.161, 0.039, 0.273);
    }
    this.batch(dancer);
  }
  private step(time: number) {
    const beat = time * 3.9;
    const hips = 0.875 - 0.054 * Math.cos(beat * 2);
    this.shoulders.position.y = hips;
    this.shoulders.rotation.set(0.028, 0.145 * Math.sin(beat), 0.061 * Math.sin(beat));
    this.fan.rotation.z = 0.073 * Math.sin(beat - 0.68);
    for (let i = 0; i < 2; i++) {
      const s = 2 * i - 1;
      const lift = Math.max(0, s * Math.cos(beat));
      const foot = i ? this.rightFoot : this.leftFoot;
      foot.position.set(s * 0.116, 0.146 * lift, 0.235 * lift);
      // Solve both links together. The supporting heel stays on the tarmac.
      const down = hips - 0.095 - foot.position.y;
      const bend = Math.acos(Math.min(1, Math.hypot(down, foot.position.z) / 0.836));
      this.upperLegs[i]!.position.y = hips;
      this.upperLegs[i]!.rotation.x = -Math.atan2(foot.position.z, down) - bend;
      this.lowerLegs[i]!.rotation.x = 2 * bend;
      this.sleeves[i]!.rotation.set(0.12, 0.42 * Math.cos(beat), s * 0.27 + 0.31 * Math.sin(beat));
    }
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    for (const t of textures) {
      t.flipY = false;
      t.colorSpace = SRGBColorSpace;
    }
    const [road, homes, crowd, mas, tree, flags, amps] = textures;
    road!.wrapS = road!.wrapT = MirroredRepeatWrapping;
    this.materials.GroveTarmac.map = road!;
    this.materials.GroveTerraces.map = homes!;
    this.materials.CarnivalPavements.map = crowd!;
    this.materials.LondonMas.map = mas!;
    this.materials.PlaneTrees.map = tree!;
    this.materials.CaribbeanFlags.map = flags!;
    this.materials.BassBins.map = amps!;
    this.root.add(this.float, this.smoke, this.dancers, this.flag);
    this.colours();
    this.masBand();
    this.part(this.float, this.cube, 0x39454b, 0, 0.97, 0, 2.6, 0.41, 6.55);
    this.part(this.float, this.cube, 0xe6b047, 0, 1.23, 0, 2.78, 0.13, 6.63);
    this.part(this.float, this.cube, 0x2e838c, 0, 1.34, -3.72, 2.22, 1.34, 1.57);
    this.part(this.float, this.cube, 0x9fbac0, 0, 1.79, -4.52, 1.89, 0.68, 0.036);
    this.part(this.float, this.cube, 0xd9953d, 0, 2.06, -3.72, 2.25, 0.16, 1.7);
    for (const side of [-1, 1]) {
      for (const z of [-3.65, 1.52, 2.48])
        this.part(
          this.float,
          this.wheel,
          0x36373a,
          side * 1.13,
          0.47,
          z,
          0.41,
          0.23,
          0.41,
        ).rotation.z = Math.PI / 2;
      for (const z of [-2.95, 2.95])
        this.part(this.float, this.cube, 0x728078, side * 1.26, 2.28, z, 0.09, 2.03, 0.09);
      this.part(this.float, this.cube, 0xd6a033, side * 1.26, 3.35, 0, 0.11, 0.15, 6.3);
    }
    for (let i = 0; i < 3; i++) {
      const x = i % 2 === 0 ? -0.66 : 0.66,
        z = -1.95 + i * 1.87;
      const skin = [0x78513b, 0xb38059, 0x9b6b51][i]!;
      this.part(
        this.float,
        this.sphere,
        [0xcb583e, 0x327f87, 0xd8ad43][i]!,
        x,
        2.3,
        z,
        0.23,
        0.39,
        0.16,
      );
      this.part(this.float, this.sphere, skin, x, 2.83, z, 0.143, 0.17, 0.135);
      this.part(this.float, this.sphere, 0x483b33, x, 2.94, z, 0.145, 0.075, 0.13);
      for (const side of [-1, 1]) {
        this.part(this.float, this.cube, 0x3e5260, x + side * 0.1, 1.7, z, 0.16, 0.85, 0.17);
        const g = new Group();
        g.position.set(x + side * 0.22, 2.47, z - 0.07);
        this.arms.push(g);
        this.float.add(g);
        this.part(g, this.sphere, skin, 0, -0.08, -0.115, 0.066, 0.096, 0.147);
        this.part(g, this.cube, 0x9b7757, 0, -0.12, -0.33, 0.025, 0.025, 0.32);
      }
      this.part(this.float, this.bowl, 0xc4ced0, x, 2.33, z - 0.52, 0.47, 0.21, 0.43);
      for (const side of [-1, 1])
        this.part(
          this.float,
          this.cube,
          0x747e80,
          x + side * 0.39,
          1.81,
          z - 0.52,
          0.034,
          0.99,
          0.044,
        );
    }
    for (let i = 0; i < 6; i++) this.smoke.add(new Mesh(this.sphere, this.vapour));
    this.stand(this.smoke, 5630, -6.4);
  }
  update(metres: number, time: number) {
    this.flag.visible = Math.abs(metres - 89) < 155;
    this.shown.flagFold = null;
    if (this.flag.visible) {
      const p = this.cloth.getAttribute('position');
      for (let i = 0; i < p.count; i++) {
        const u = (i % 25) / 24,
          v = Math.floor(i / 25) / 5;
        const wave = time * 3.15 - u * 8.9 + v * 0.85;
        p.setXYZ(
          i,
          -1.49 + u * (2.87 + 0.042 * Math.cos(wave)),
          (0.5 - v) * 1.52 + u * (0.077 * Math.sin(wave) - 0.212),
          u * 0.276 * Math.sin(wave),
        );
      }
      p.needsUpdate = true;
      this.shown.flagFold = p.getZ(24);
    }
    this.dancers.visible = Math.abs(metres - 1042.62) < 147;
    this.shown.masStep = null;
    this.shown.plumeTilt = null;
    if (this.dancers.visible) {
      this.step(time);
      this.shown.masStep = this.leftFoot.position.y - this.rightFoot.position.y;
      this.shown.plumeTilt = this.fan.rotation.z;
    }
    this.float.visible = Math.abs(metres - 3090) < 190;
    this.shown.panTravel = null;
    if (this.float.visible) {
      const d = metres + 11 + 2.8 * Math.sin(time * 0.22);
      this.stand(this.float, d, 1.5);
      this.shown.panTravel = d;
      for (const [i, arm] of this.arms.entries())
        arm.rotation.x = 0.24 * Math.sin(time * 5.9 + i * 1.7);
    }
    this.smoke.visible = Math.abs(metres - 5630) < 145;
    this.shown.smokeRise = null;
    if (this.smoke.visible) {
      for (const [i, puff] of this.smoke.children.entries()) {
        const p = (time * 0.28 + i / 6) % 1;
        puff.position.set(
          0.17 * Math.sin(p * 6 + i) + p * 0.73,
          1.11 + p * 2.32,
          0.13 * Math.cos(i) + p * 0.34,
        );
        puff.scale.set(0.18 + p * 0.37, 0.12 + p * 0.25, 0.17 + p * 0.29);
      }
      this.shown.smokeRise = this.smoke.children[0]!.position.y;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    // Slide the target with the rider. A fixed point can swing through the
    // rear hemisphere as the rider passes the pole or the moving band.
    const stop = stops.find(([at]) => Math.abs(metres - at) < 68);
    if (!stop) return;
    const [at, lane, rise, lift] = stop;
    const t = Math.max(0, 1 - Math.abs(metres - at) / 68);
    const rider = this.course.place(metres, 0, this.p);
    const focus = this.course.place(metres + 14, lane, this.t);
    landmarkView(camera, ahead, rider, focus, t * t * (3 - 2 * t), rise, lift);
  }
  report() {
    return this.shown;
  }
  dispose() {
    this.root.clear();
    this.float.clear();
    this.smoke.clear();
    this.dancers.clear();
    for (const d of [
      this.sphere,
      this.cube,
      this.wheel,
      this.bowl,
      this.vapour,
      this.cloth,
      this.costume,
      this.feather,
      this.disc,
      this.shade,
      ...this.parts,
      ...this.dyes.values(),
      ...Object.values(this.materials),
      ...this.textures,
    ])
      d.dispose();
    this.dyes.clear();
  }
}
