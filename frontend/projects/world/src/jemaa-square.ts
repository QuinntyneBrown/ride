import { roadView } from './road-view';
import { positionWorld, vertexColor } from 'three/tsl';
import {
  CanvasTexture,
  DoubleSide,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MeshLambertMaterial,
  Object3D,
  PlaneGeometry,
  Sprite,
  SpriteMaterial,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import type { Course, CoursePlace } from './course';
import { medinaCounter } from './jemaa-square-stalls';
import { medinaScooter } from './medina-scooter';

const place = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
// Station, turn to the left, camera lift, pitch at 14 m and follow distance.
const views = [
  [80, 14, 0.38, 2.15, 7.0],
  [2160, 36, 0.18, 1.25, 5.22],
  [4320, -19, 0.17, 1.05, 5.75],
  [6680, 0, 0.08, 0.74, 5.4],
  [9240, 27, 0.2, 1.06, 5.75],
  [12240, -1.7, 0.27, 1.78, 6.4],
] as const;
function risingSmoke() {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const b = canvas.getContext('2d')!;
  for (let n = 0; n < 18; n++) {
    const x = 65 + 18 * Math.sin(n * 1.48),
      y = 108 - n * 4.7,
      r = 13 + n * 0.86;
    const g = b.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(221,205,187,.32)');
    g.addColorStop(1, 'rgba(222,204,185,0)');
    b.fillStyle = g;
    b.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  return new CanvasTexture(canvas);
}
function figureGeometry(index: number) {
  const g = new PlaneGeometry(1, 1);
  g.translate(0, 0.5, 0);
  const uv = g.getAttribute('uv');
  for (let i = 0; i < uv.count; i++) {
    // This atlas is shared with Blender’s UVs and loaded in glTF top-left orientation.
    uv.setXY(
      i,
      ((index % 2) + 0.01 + 0.98 * uv.getX(i)) / 2,
      (Math.floor(index / 2) + 0.99 - 0.98 * uv.getY(i)) / 2,
    );
  }
  return g;
}
export class JemaaSquare {
  readonly root = new Group();
  private readonly sellers = new MeshBasicMaterial({ side: DoubleSide });
  private readonly buildings = new MeshBasicMaterial({ side: DoubleSide });
  private readonly lanterns = new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.42 });
  private readonly people = new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.42 });
  private readonly paving = new MeshBasicNodeMaterial({ side: DoubleSide });
  private readonly plaza = new MeshBasicNodeMaterial({ side: DoubleSide });
  private readonly bulbs = new MeshBasicMaterial({
    side: DoubleSide,
    toneMapped: false,
    vertexColors: true,
    fog: false,
  });
  readonly materials = {
    MedinaBulbs: this.bulbs,
    SoukGoods: this.sellers,
    MedinaFacades: this.buildings,
    SoukLanterns: this.lanterns,
    SquareFamilies: this.people,
    MedinaPaving: this.paving,
    JemaaSquare: this.plaza,
  };
  private readonly vapour = risingSmoke();
  private readonly smokeInk = new SpriteMaterial({
    map: this.vapour,
    transparent: true,
    opacity: 0.61,
    depthWrite: false,
  });
  private readonly plumes = Array.from({ length: 24 }, () => new Sprite(this.smokeInk));
  private readonly vehiclePaint = new MeshLambertMaterial({ vertexColors: true });
  private readonly tea = medinaCounter(this.vehiclePaint, true);
  private readonly grill = medinaCounter(this.vehiclePaint, false);
  private readonly scooter = medinaScooter(this.vehiclePaint);
  private readonly figures = [0, 1, 2, 3].map(figureGeometry);
  private readonly players = [
    new Mesh(this.figures[0]!, this.people),
    new Mesh(this.figures[1]!, this.people),
  ];
  private readonly cart = new Mesh(this.figures[2]!, this.people);
  private readonly audience = new InstancedMesh(this.figures[3]!, this.people, 7);
  private readonly p = place();
  private readonly origin = place();
  private readonly pose = new Object3D();
  private readonly drawn = {
    teaLift: null as number | null,
    fanSweep: null as number | null,
    smokeHeight: null as number | null,
    scooterStation: null as number | null,
    musicianTilt: null as number | null,
  };
  static async load(course: Course) {
    const loader = new TextureLoader();
    const results = await Promise.allSettled(
      ['stalls', 'medina', 'performers'].map((n) =>
        loader.loadAsync('courses/marrakech-' + n + '.webp'),
      ),
    );
    const images: Texture[] = [];
    for (const r of results) if (r.status === 'fulfilled') images.push(r.value);
    const error = results.find((r) => r.status === 'rejected');
    if (error) {
      for (const i of images) i.dispose();
      throw error.reason;
    }
    return new JemaaSquare(course, images);
  }
  private constructor(
    private readonly course: Course,
    private readonly images: Texture[],
  ) {
    for (const image of images) {
      image.colorSpace = SRGBColorSpace;
      image.flipY = false;
    }
    const [goods, medina, artists] = images as [Texture, Texture, Texture];
    this.sellers.map = goods;
    this.buildings.map = this.lanterns.map = medina;
    this.people.map = artists;
    const grain = positionWorld.z
      .mul(46.17)
      .add(positionWorld.x.mul(33.1))
      .sin()
      .mul(3826.7)
      .fract();
    // Stagger the stone joints and vary the sandstone tint by block.
    const row = positionWorld.z.mul(3.36);
    const block = positionWorld.x.mul(1.86).add(row.floor().mul(0.5));
    const tint = block.floor().mul(16.49).add(row.floor().mul(35.22)).sin().mul(918.2).fract();
    const joint = block.fract().smoothstep(0.004, 0.032).mul(row.fract().smoothstep(0.003, 0.051));
    this.paving.colorNode = vertexColor().rgb.mul(
      joint.mul(0.205).add(tint.mul(0.14)).add(grain.mul(0.067)).add(0.4),
    );
    this.plaza.colorNode = vertexColor().rgb.mul(
      joint.mul(0.19).add(tint.mul(0.11)).add(grain.mul(0.051)).add(0.42),
    );
    this.audience.frustumCulled = false;
    for (let i = 0; i < 7; i++) {
      const angle = -1.4 + i * 0.47;
      const p = course.place(9266 + 6 * Math.cos(angle), -5.4 - 5 * Math.sin(angle), this.p);
      this.pose.position.set(p.x, p.y, p.z);
      this.pose.rotation.y = p.heading + angle * 0.45;
      this.pose.scale.set(2.95, 1.82, 1);
      this.pose.updateMatrix();
      this.audience.setMatrixAt(i, this.pose.matrix);
    }
    for (const [stall, station, lane, turn] of [
      [this.tea, 86.25, 5.86, -0.88],
      [this.grill, 2160.8, -5.27, 0.79],
    ] as const) {
      const p = course.place(station, lane, this.p);
      stall.root.position.set(p.x, p.y - 0.155, p.z);
      stall.root.rotation.y = p.heading + turn;
      this.root.add(stall.root);
    }
    this.root.add(...this.plumes, this.scooter, this.cart, ...this.players, this.audience);
  }
  update(metres: number, time: number) {
    this.tea.root.visible = Math.abs(metres - 86.25) < 175;
    this.grill.root.visible = Math.abs(metres - 2160.8) < 175;
    this.tea.hand.rotation.x = -0.16 + 0.55 * Math.sin(time * 1.85);
    this.grill.hand.rotation.x = -0.18 + 0.29 * Math.sin(time * 7.8);
    this.drawn.teaLift = this.tea.root.visible ? this.tea.hand.rotation.x : null;
    this.drawn.fanSweep = this.grill.root.visible ? this.grill.hand.rotation.x : null;
    this.drawn.smokeHeight = null;
    const row = Math.floor(metres / 24);
    for (let n = 0; n < this.plumes.length; n++) {
      const sprite = this.plumes[n]!;
      const index = row - 2 + Math.floor(n / 2);
      const near = n % 2 === 0;
      const d = index === 90 ? 2160 : index * 24 + 3;
      sprite.visible = (d >= 0 && d < 2690) || (d >= 9080 && d < 10030);
      if (!sprite.visible) continue;
      const phase = (time * 0.15 + index * 0.365 + (near ? 0 : 0.38) + 1) % 1;
      const lane = near ? (index === 90 ? -5.27 - phase * 1.93 : -9.2) : 11.7;
      const p = this.course.place(d, lane, this.p);
      // Seed by stall rather than sprite index to keep every plume continuous.
      sprite.position.set(
        p.x,
        p.y + 0.94 + phase * 4.05,
        p.z + 0.64 * phase + 0.36 * Math.sin(phase * 4 + index),
      );
      const scale = Math.sin(Math.PI * phase);
      sprite.scale.set(3.15 * scale, 4.9 * scale, 1);
      if (this.drawn.smokeHeight === null && d >= metres)
        this.drawn.smokeHeight = sprite.position.y;
    }
    const offset = 23 - time * 3.17,
      station = Math.ceil((metres + 7 - offset) / 80) * 80 + offset;
    this.scooter.visible = station > 5250 && station < 8210;
    this.drawn.scooterStation = this.scooter.visible ? station : null;
    if (this.scooter.visible) {
      const p = this.course.place(station, -1.12, this.p);
      this.scooter.position.set(p.x, p.y + 0.03, p.z);
      this.scooter.rotation.set(-p.pitch, p.heading + Math.PI, 0.014 * Math.sin(time * 0.6), 'YXZ');
    }
    this.cart.visible = Math.abs(metres - 4320) < 175;
    if (this.cart.visible) {
      const p = this.course.place(4348 + 13 * Math.sin(time * 0.086), -2.48, this.p);
      this.cart.position.set(p.x, p.y + 0.03 + 0.019 * Math.sin(time * 4.1), p.z);
      this.cart.rotation.y = p.heading + 0.85;
      this.cart.scale.set(3.47, 1.72, 1);
    }
    this.drawn.musicianTilt = null;
    this.audience.visible = Math.abs(metres - 9240) < 190;
    for (let i = 0; i < 2; i++) {
      const m = this.players[i]!;
      m.visible = this.audience.visible;
      if (!m.visible) continue;
      const q = this.course.place(9261 + i * 1.68, -3.8 - i * 1.12, this.p);
      m.position.set(q.x, q.y + 0.02, q.z);
      m.rotation.set(0, q.heading + 0.25, 0.045 * Math.sin(time * 2.75 + i), 'YXZ');
      m.scale.set(i ? 1.15 : 1.63, i ? 1.84 : 1.22, 1);
      if (i === 1) this.drawn.musicianTilt = m.rotation.z;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    // An offset from the moving road tangent cannot turn behind the bike.
    // A fixed close target used to swing the camera abruptly at 6712 m.
    for (const [station, turn, lift, rise, back] of views) {
      const weight = 1 - Math.abs(metres - station) / 73;
      if (weight <= 0) continue;
      const rider = this.course.place(metres, 0, this.origin);
      const angle = (turn * Math.PI) / 180,
        h = rider.heading + angle;
      const grade = Math.tan(rider.pitch) * Math.cos(angle);
      roadView(
        camera,
        ahead,
        rider,
        rider.x - 16 * Math.sin(h),
        rider.z - 16 * Math.cos(h),
        weight * weight * (3 - 2 * weight),
        lift - back * grade,
        rise + 14 * grade,
        back,
      );
      break;
    }
  }
  report() {
    return this.drawn;
  }
  dispose() {
    this.root.clear();
    for (const item of [
      ...this.images,
      ...Object.values(this.materials),
      ...this.figures,
      this.audience,
      this.tea.base.geometry,
      this.tea.hand.geometry,
      this.grill.base.geometry,
      this.grill.hand.geometry,
      this.vehiclePaint,
      this.scooter.geometry,
      this.vapour,
      this.smokeInk,
    ])
      item.dispose();
  }
}
