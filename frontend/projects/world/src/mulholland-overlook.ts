import { roadView } from './road-view';
import { positionWorld, sin, vertexColor } from 'three/tsl';
import {
  BoxGeometry,
  BufferAttribute,
  CircleGeometry,
  ConeGeometry,
  BufferGeometry,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MeshLambertMaterial,
  PlaneGeometry,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Course, CoursePlace } from './course';
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
// Centre, turn from the rider's heading in degrees (+left), eye lift,
// sightline height above the grade and follow distance, all in metres.
const stops = [
  [80, -3.2, 0.31, 0.64, 5.34],
  [2630, 41.5, 1.34, -0.46, 5.95],
  [5190, -23, 0.59, 1.46, 5.61],
  [8270, 35, 0.28, 1.95, 5.7],
  [12060, -41, 1.16, -0.57, 5.9],
  [16420, 41, 1.19, -0.5, 5.91],
] as const;
function roadsterBody() {
  const vertices: number[] = [],
    indices: number[] = [];
  for (const [i, [z, w, y]] of [
    [-2.15, 0.72, 0.62],
    [-1.81, 0.92, 0.81],
    [-0.74, 0.96, 0.88],
    [0.4, 0.94, 0.83],
    [1.55, 0.92, 0.84],
    [2.06, 0.8, 0.71],
  ].entries()) {
    for (const [x, up] of [
      [-w! * 0.84, 0.33],
      [-w!, y! - 0.13],
      [-w! * 0.85, y!],
      [w! * 0.85, y!],
      [w!, y! - 0.13],
      [w! * 0.84, 0.33],
    ])
      vertices.push(x!, up!, z!);
    if (i)
      for (let j = 0; j < 6; j++) {
        const a = (i - 1) * 6 + j,
          b = (i - 1) * 6 + ((j + 1) % 6);
        indices.push(a, a + 6, b + 6, a, b + 6, b);
      }
  }
  for (let j = 1; j < 5; j++) indices.push(0, j, j + 1, 30, 31 + j, 30 + j);
  const geo = new BufferGeometry();
  geo.setAttribute('position', new Float32BufferAttribute(vertices, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}
export class MulhollandOverlook {
  readonly root = new Group();
  readonly materials = {
    RidgePavement: new MeshBasicNodeMaterial({ side: DoubleSide }),
    CanyonPlants: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.45 }),
    LosAngelesBasin: new MeshBasicMaterial({
      side: DoubleSide,
      transparent: true,
      depthWrite: false,
    }),
    ValleyGrid: new MeshBasicMaterial({ side: DoubleSide, transparent: true, depthWrite: false }),
    MountLeeSlope: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.36 }),
    MountLeeLetters: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.41 }),
    MulhollandSigns: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.43 }),
  };
  private readonly p = point();
  private readonly t = point();
  private readonly car = new Group();
  private readonly sage = new Group();
  private readonly visitor = new Group();
  private readonly shoulders = new Group();
  private readonly body = roadsterBody();
  private readonly cube = new BoxGeometry(1, 1, 1);
  private readonly ball = new SphereGeometry(1, 12, 8);
  private readonly wheel = new CylinderGeometry(1, 1, 1, 16);
  private readonly blade = new PlaneGeometry(2.85, 1.65);
  private readonly foliage = new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.43 });
  private readonly paints = new Map<number, MeshLambertMaterial>();
  private readonly tyres: Group[] = [];
  private readonly coyote = new Group();
  private readonly muzzle = new Group();
  private readonly ear = new ConeGeometry(1, 1, 7);
  private readonly finish = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
  private readonly parts: BufferGeometry[] = [];
  private readonly disc = new CircleGeometry(1, 20).rotateX(-Math.PI / 2);
  private readonly shade = new MeshBasicMaterial({
    color: 0x2a1921,
    opacity: 0.51,
    transparent: true,
    depthWrite: false,
  });
  private readonly shown = {
    wheelRoll: null as number | null,
    coyoteLift: null as number | null,
    carTravel: null as number | null,
    sageSway: null as number | null,
    viewerTurn: null as number | null,
  };
  static async load(course: Course) {
    const res = await Promise.allSettled(
      ['plants', 'downtown', 'valley', 'letters', 'signs', 'lee'].map((n) =>
        new TextureLoader().loadAsync('courses/mulholland-' + n + '.webp'),
      ),
    );
    const imgs = res.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : [])),
      fail = res.find((r) => r.status === 'rejected');
    if (fail) {
      for (const img of imgs) img.dispose();
      throw fail.reason;
    }
    return new MulhollandOverlook(course, imgs);
  }
  private material(c: number) {
    let m = this.paints.get(c);
    if (!m) {
      m = new MeshLambertMaterial({ color: c, side: DoubleSide });
      this.paints.set(c, m);
    }
    return m;
  }
  private part(
    g: Group,
    geo: BufferGeometry,
    c: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
  ) {
    const m = new Mesh(geo, this.material(c));
    m.position.set(x, y, z);
    m.scale.set(w, h, d);
    g.add(m);
    return m;
  }
  private constructor(
    private readonly course: Course,
    private readonly images: Texture[],
  ) {
    const [plant, basin, valley, letters, signs, lee] = images as [
      Texture,
      Texture,
      Texture,
      Texture,
      Texture,
      Texture,
    ];
    for (const img of images) {
      img.colorSpace = SRGBColorSpace;
      img.flipY = false;
    }
    this.materials.CanyonPlants.map = plant;
    this.materials.LosAngelesBasin.map = basin;
    this.materials.ValleyGrid.map = valley;
    this.materials.MountLeeLetters.map = letters;
    this.materials.MountLeeSlope.map = lee;
    this.materials.MulhollandSigns.map = signs;
    this.materials.RidgePavement.colorNode = vertexColor().rgb.mul(
      sin(positionWorld.x.mul(72).add(positionWorld.z.mul(89)))
        .mul(0.034)
        .add(0.96),
    );
    this.convertible();
    this.coyoteAtTurnout();
    this.foliage.map = plant;
    const uv = this.blade.attributes['uv']!;
    for (let i = 0; i < uv.count; i++) {
      uv.setXY(i, 2 / 3 + uv.getX(i) / 3, 1 - uv.getY(i));
    }
    const sage = course.place(5220, 5.95, this.p);
    this.sage.position.set(sage.x, sage.y + 0.03, sage.z);
    for (let i = 0; i < 4; i++) {
      const m = new Mesh(this.blade, this.foliage);
      m.position.set(i * 0.58, 0.78, -i * 0.67);
      m.rotation.y = 0.55 * i;
      this.sage.add(m);
    }
    const v = course.place(16462, -12.8, this.p);
    this.visitor.position.set(v.x, v.y + 0.09, v.z);
    this.visitor.rotation.y = v.heading + 1.15;
    this.visitor.add(this.shoulders);
    for (const s of [-1, 1])
      this.part(this.visitor, this.cube, 0x565652, s * 0.115, 0.46, 0, 0.15, 0.9, 0.19);
    this.shoulders.position.y = 0.91;
    this.part(this.shoulders, this.ball, 0x668985, 0, 0.26, 0, 0.235, 0.34, 0.16);
    this.part(this.shoulders, this.ball, 0xbf9575, 0, 0.72, 0, 0.145, 0.17, 0.14);
    this.part(this.shoulders, this.ball, 0x78604d, 0, 0.84, 0, 0.172, 0.08, 0.15);
    for (const s of [-1, 1]) {
      this.part(
        this.shoulders,
        this.ball,
        0xb88b6f,
        s * 0.21,
        0.43,
        -0.1,
        0.076,
        0.16,
        0.083,
      ).rotation.x = 0.6;
      this.part(this.shoulders, this.ball, 0xb88b6f, s * 0.15, 0.49, -0.23, 0.12, 0.067, 0.096);
    }
    this.part(this.shoulders, this.cube, 0x363937, 0, 0.59, -0.27, 0.23, 0.13, 0.12);
    this.root.add(this.car, this.coyote, this.sage, this.visitor);
  }
  // Rigid details share one vertex-coloured mesh per joint. Keep the wheels
  // and head free to move, even on Low, without drawing each bolt separately.
  private batch(parent: Group) {
    const parts: BufferGeometry[] = [];
    for (const object of [...parent.children]) {
      if (object instanceof Group) this.batch(object);
      if (!(object instanceof Mesh) || !(object.material instanceof MeshLambertMaterial)) continue;
      object.updateMatrix();
      const geometry: BufferGeometry = object.geometry.clone().applyMatrix4(object.matrix);
      geometry.deleteAttribute('uv');
      const colours = new Float32Array(3 * geometry.getAttribute('position').count);
      for (let j = 0; j < colours.length; j += 3) object.material.color.toArray(colours, j);
      geometry.setAttribute('color', new BufferAttribute(colours, 3));
      parts.push(geometry);
      object.removeFromParent();
    }
    if (!parts.length) return;
    const merged = mergeGeometries(parts);
    this.parts.push(merged);
    parent.add(new Mesh(merged, this.finish));
    for (const part of parts) part.dispose();
  }

  private shadow(parent: Group, x: number, y: number, z: number, width: number, depth: number) {
    const mark = new Mesh(this.disc, this.shade);
    mark.scale.set(width, 1, depth);
    mark.position.set(x, y, z);
    parent.add(mark);
  }

  private convertible() {
    const chrome = 0xe7e1ca,
      red = 0xdc2918,
      leather = 0xffcb8e,
      dark = 0x282025;
    const car = this.car;
    car.add(new Mesh(this.body, this.material(red)));
    this.part(car, this.cube, dark, 0, 0.864, 0.04, 1.52, 0.049, 1.53);
    this.part(car, this.cube, chrome, 0, 0.884, 0.764, 1.57, 0.039, 0.06);
    this.part(car, this.cube, 0x733b2b, 0, 1.004, 0.58, 1.39, 0.3, 0.21);
    this.part(car, this.cube, leather, 0, 1.07, 0.66, 1.37, 0.169, 0.16);
    this.part(car, this.cube, 0x748da6, 0, 1.076, -0.64, 1.52, 0.524, 0.048).rotation.x = 0.467;
    this.part(car, this.cube, chrome, 0, 1.32, -0.518, 1.61, 0.05, 0.053);
    this.part(car, this.cube, chrome, 0, 0.467, 2.093, 1.77, 0.113, 0.144);
    this.part(car, this.cube, chrome, 0, 0.443, -2.147, 1.65, 0.105, 0.106);
    this.part(car, this.cube, dark, 0, 0.615, 2.074, 1.47, 0.126, 0.038);
    this.part(car, this.cube, 0xe6b968, 0, 0.575, 2.103, 0.334, 0.16, 0.025);
    for (const s of [-1, 1]) {
      this.part(car, this.cube, chrome, s * 0.77, 1.094, -0.635, 0.047, 0.54, 0.046).rotation.x =
        0.467;
      this.part(car, this.cube, red, s * 0.802, 0.734, 1.36, 0.114, 0.205, 1.46).rotation.x = 0.039;
      this.part(car, this.cube, chrome, s * 0.837, 0.839, 1.35, 0.045, 0.041, 1.46).rotation.x =
        0.039;
      this.part(car, this.cube, chrome, s * 0.936, 0.583, 0.022, 0.031, 0.053, 3.02);
      this.part(car, this.ball, chrome, s * 0.974, 1.017, -0.454, 0.108, 0.055, 0.071);
      this.part(car, this.cube, chrome, s * 0.81, 0.948, -0.451, 0.3, 0.05, 0.043).rotation.z =
        s * 0.492;
      this.part(car, this.cube, 0xffe990, s * 0.53, 0.606, -2.163, 0.31, 0.149, 0.033);
      this.part(car, this.cube, 0xff240b, s * 0.651, 0.63, 2.107, 0.244, 0.106, 0.061);
      this.part(car, this.cube, leather, s * 0.387, 1.02, 0.255, 0.607, 0.38, 0.18).rotation.x =
        0.136;
      this.part(car, this.ball, leather, s * 0.387, 1.225, 0.296, 0.166, 0.123, 0.085);
      for (const z of [-1.29, 1.34]) {
        const tyre = new Group();
        this.tyres.push(tyre);
        tyre.position.set(s * 0.851, 0.335, z);
        car.add(tyre);
        for (const [depth, w, r, c] of [
          [0, 0.221, 0.335, 0x211d20],
          [0.108, 0.019, 0.265, 0xffefd1],
          [0.12, 0.019, 0.193, dark],
          [0.13, 0.024, 0.163, chrome],
          [0.152, 0.019, 0.057, red],
        ] as const) {
          this.part(tyre, this.wheel, c, s * depth, 0, 0, r, w, r).rotation.z = Math.PI * 0.5;
        }
        for (let i = 0; i < 6; i++) {
          const phase = (i * Math.PI) / 3;
          this.part(
            tyre,
            this.ball,
            0x534943,
            s * 0.147,
            0.121 * Math.cos(phase),
            0.121 * Math.sin(phase),
            0.013,
            0.032,
            0.021,
          ).rotation.x = phase;
        }
      }
    }
    // One driver behind the wheel, with two forearms extending to the rim.
    this.part(car, this.ball, 0x32857d, -0.386, 1.078, -0.02, 0.236, 0.285, 0.165);
    this.part(car, this.ball, 0xb37450, -0.386, 1.382, -0.064, 0.118, 0.146, 0.123);
    this.part(car, this.ball, 0x423330, -0.386, 1.466, -0.041, 0.131, 0.109, 0.132);
    this.part(car, this.ball, dark, -0.386, 1.059, -0.348, 0.176, 0.13, 0.052);
    for (const x of [-0.57, -0.202]) {
      this.part(car, this.ball, 0xb37450, x, 1.104, -0.213, 0.064, 0.078, 0.178).rotation.x = 0.37;
    }
    this.shadow(car, 0, 0.013, 0.09, 1.054, 2.304);
    this.batch(car);
  }

  private drive(metres: number, time: number) {
    this.car.visible = metres < 650 || Math.abs(metres - 8300) < 160;
    this.shown.carTravel = this.shown.wheelRoll = null;
    if (!this.car.visible) return;
    const lane = 2.36;
    // Let it disappear around the next bend instead of cutting it off
    // directly ahead of the handlebars.
    const gap =
      metres < 650 ? Math.max(0, metres - 470) : Math.max(0, Math.abs(metres - 8300) - 38);
    const separation = 0.83 * (gap - 19 + 19 * Math.exp(-gap / 19));
    const d = metres + 14 + separation + 3.55 * Math.sin(time * 0.16);
    const p = this.course.pavedPlace(d, lane, this.p);
    this.car.position.set(p.x, p.y, p.z);
    this.car.rotation.set(p.pitch, p.heading, 0, 'YXZ');
    // The front wheels crest a rise before the chassis does. Project each
    // contact patch along the bend and give its hub an independent travel.
    const cos = Math.cos(p.pitch),
      sin = Math.sin(p.pitch);
    const ux = Math.cos(p.heading),
      uz = -Math.sin(p.heading);
    for (const tyre of this.tyres) {
      const { x, z } = tyre.position;
      const px = p.x + ux * x - uz * z * cos,
        pz = p.z + uz * x + ux * z * cos;
      let along = d - z;
      for (let i = 0; i < 2; i++) {
        const nearest = this.course.place(along, lane + x, this.t);
        along -=
          (px - nearest.x) * Math.sin(nearest.heading) +
          (pz - nearest.z) * Math.cos(nearest.heading);
      }
      const road = this.course.pavedPlace(along, lane + x, this.t);
      tyre.position.y = 0.334 + (road.y - p.y + z * sin) / cos;
      tyre.rotation.x = -d / 0.335;
    }
    this.shown.carTravel = d;
    this.shown.wheelRoll = this.tyres[0]!.rotation.x;
  }

  private coyoteAtTurnout() {
    const ledge = this.course.place(2634, -8.95, this.p);
    const body = this.coyote,
      head = this.muzzle;
    body.position.set(ledge.x, ledge.y + 0.36, ledge.z);
    body.rotation.y = ledge.heading - 0.22;
    body.scale.setScalar(1.34);
    const coat = 0xd59b56,
      dark = 0x48352d,
      throat = 0xffdb9e;
    this.part(body, this.ball, coat, 0, 0.538, 0.034, 0.157, 0.227, 0.414);
    this.part(body, this.ball, throat, 0, 0.438, 0.002, 0.13, 0.144, 0.322);
    this.part(body, this.ball, 0x8f623a, 0, 0.661, 0.044, 0.124, 0.111, 0.374);
    this.part(body, this.ball, coat, 0, 0.532, 0.328, 0.15, 0.192, 0.197);
    this.part(body, this.ball, coat, 0, 0.695, -0.257, 0.155, 0.225, 0.158).rotation.x = -0.334;
    this.part(body, this.ball, throat, 0, 0.671, -0.305, 0.122, 0.201, 0.139).rotation.x = -0.325;
    for (const s of [-1, 1]) {
      const z = s * 0.04;
      this.part(body, this.ball, coat, 0.094 * s, 0.448, -0.207 + z, 0.061, 0.205, 0.081);
      this.part(body, this.wheel, 0xc38c56, 0.094 * s, 0.201, -0.217 + z, 0.031, 0.355, 0.033);
      this.part(body, this.ball, dark, 0.094 * s, 0.033, -0.246 + z, 0.052, 0.034, 0.09);
      this.part(body, this.ball, coat, 0.1 * s, 0.416, 0.296 - z, 0.071, 0.211, 0.118).rotation.x =
        0.205;
      this.part(body, this.wheel, coat, 0.1 * s, 0.239, 0.331 - z, 0.047, 0.216, 0.047).rotation.x =
        -0.59;
      this.part(
        body,
        this.wheel,
        0xc38c56,
        0.1 * s,
        0.106,
        0.372 - z,
        0.032,
        0.157,
        0.032,
      ).rotation.x = 0.114;
      this.part(body, this.ball, dark, 0.1 * s, 0.033, 0.336 - z, 0.056, 0.034, 0.092);
    }
    this.part(body, this.ball, coat, 0, 0.392, 0.624, 0.106, 0.132, 0.318).rotation.x = 0.748;
    this.part(body, this.ball, dark, 0.013, 0.199, 0.829, 0.067, 0.069, 0.124).rotation.x = 0.643;
    body.add(head);
    head.position.set(0, 0.789, -0.313);
    this.part(head, this.ball, coat, 0, 0.059, -0.082, 0.14, 0.14, 0.161);
    this.part(head, this.ball, throat, 0, -0.006, -0.175, 0.103, 0.069, 0.129);
    this.part(head, this.ball, coat, 0, 0.044, -0.226, 0.081, 0.065, 0.147);
    this.part(head, this.ball, 0x211821, 0, 0.045, -0.353, 0.046, 0.036, 0.041);
    this.part(head, this.ball, dark, 0, -0.021, -0.254, 0.065, 0.022, 0.092);
    this.part(head, this.ball, throat, 0, -0.041, -0.233, 0.059, 0.024, 0.104);
    for (const s of [-1, 1]) {
      this.part(head, this.ear, coat, 0.076 * s, 0.234, -0.045, 0.076, 0.221, 0.063).rotation.z =
        -s * 0.21;
      this.part(head, this.ear, dark, 0.074 * s, 0.229, -0.079, 0.047, 0.166, 0.036).rotation.z =
        -s * 0.21;
      this.part(head, this.ball, throat, 0.106 * s, 0.085, -0.167, 0.032, 0.029, 0.047);
      this.part(head, this.ball, 0x211721, 0.115 * s, 0.074, -0.183, 0.027, 0.022, 0.027);
    }
    this.shadow(body, 0, 0.006, 0.05, 0.217, 0.539);
    this.batch(body);
  }

  private sniff(metres: number, time: number) {
    this.coyote.visible = Math.abs(metres - 2634) < 90;
    this.shown.coyoteLift = null;
    if (!this.coyote.visible) return;
    const lift = 0.16 + 0.235 * Math.sin(time * 1.52) + 0.034 * Math.sin(time * 7.87);
    this.muzzle.rotation.set(lift, -0.61 + 0.247 * Math.sin(time * 0.874), -0.07, 'YXZ');
    this.shown.coyoteLift = this.muzzle.rotation.x;
  }

  update(metres: number, time: number) {
    this.drive(metres, time);
    this.sniff(metres, time);
    this.sage.visible = Math.abs(metres - 5220) < 175;
    this.shown.sageSway = null;
    if (this.sage.visible) {
      this.sage.rotation.z = 0.058 * Math.sin(time * 1.77);
      this.shown.sageSway = this.sage.rotation.z;
    }
    this.visitor.visible = Math.abs(metres - 16462) < 190;
    this.shown.viewerTurn = null;
    if (this.visitor.visible) {
      this.shoulders.rotation.y = 0.4 * Math.sin(time * 0.68);
      this.shown.viewerTurn = this.shoulders.rotation.y;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    // Move the target with the bicycle. Aiming at a fixed pole made the
    // camera change direction abruptly when the rider passed it.
    const stop = stops.find(([at]) => Math.abs(metres - at) < 84);
    if (!stop) return;
    const [at, turn, lift, rise, distance] = stop;
    const weight = 1 - Math.abs(at - metres) / 84;
    const rider = this.course.place(metres, 0, this.p);
    const angle = (turn * Math.PI) / 180;
    const heading = rider.heading + angle;
    const grade = Math.tan(rider.pitch) * Math.cos(angle);
    roadView(
      camera,
      ahead,
      rider,
      rider.x - 16 * Math.sin(heading),
      rider.z - 16 * Math.cos(heading),
      weight * weight * (3 - 2 * weight),
      lift - distance * grade,
      rise + 14 * grade,
      distance,
    );
  }
  report() {
    return this.shown;
  }
  dispose() {
    this.root.clear();
    for (const g of [
      this.car,
      this.coyote,
      this.muzzle,
      ...this.tyres,
      this.sage,
      this.visitor,
      this.shoulders,
    ])
      g.clear();
    for (const item of [
      this.ear,
      this.disc,
      this.shade,
      this.finish,
      ...this.parts,
      this.body,
      this.cube,
      this.ball,
      this.wheel,
      this.blade,
      this.foliage,
      ...this.paints.values(),
      ...this.images,
      ...Object.values(this.materials),
    ])
      item.dispose();
    this.paints.clear();
  }
}
