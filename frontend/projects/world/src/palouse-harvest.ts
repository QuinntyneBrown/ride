import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { aimAtLandmark } from './road-view';
import {
  BoxGeometry,
  BufferGeometry,
  BufferAttribute,
  Float32BufferAttribute,
  DynamicDrawUsage,
  InstancedMesh,
  CylinderGeometry,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  SphereGeometry,
  TorusGeometry,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import {
  cameraPosition,
  mix,
  texture,
  uv,
  vec3,
  positionWorld,
  sin,
  uniform,
  vertexColor,
} from 'three/tsl';
import type { Course, CoursePlace } from './course';
type XYZ = [number, number, number];
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const views = [
  [80, 112, 1.9, 2.4],
  [2760, 2799, -13.4, 3.67],
  [5480, 5519, 13.4, 2.2],
  [8250, 8302, -24, 8],
  [12320, 12770, -927, 87],
  [17620, 17760, -500, -8],
] as const;
export class PalouseHarvest {
  readonly root = new Group();
  readonly materials = {
    ButteView: new MeshBasicMaterial({ side: DoubleSide, fog: false, alphaTest: 0.42 }),
    PalouseOverlook: new MeshBasicMaterial({ side: DoubleSide, fog: false, alphaTest: 0.42 }),
    LoessFields: new MeshBasicNodeMaterial({ side: DoubleSide }),
    PalouseLanes: new MeshBasicNodeMaterial({ side: DoubleSide }),
    PalouseCrops: new MeshBasicNodeMaterial({ side: DoubleSide, alphaTest: 0.46 }),
    WhitmanBarn: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.41 }),
    PalouseMachines: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.39 }),
    WheatClouds: new MeshBasicNodeMaterial({
      side: DoubleSide,
      transparent: true,
      depthWrite: false,
      fog: false,
    }),
  };
  private readonly cube = new BoxGeometry();
  private readonly round = new CylinderGeometry(1, 1, 1, 12);
  private readonly globe = new SphereGeometry(1, 10, 7);
  private readonly finish = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
  private readonly geo = new Set<BufferGeometry>([this.cube, this.round, this.globe]);
  private readonly paints = new Map<number, MeshBasicMaterial>();
  private readonly bird = new Group();
  private readonly head = new Group();
  private readonly bill = new Group();
  private readonly pump = new Group();
  private readonly fan = new Group();
  private readonly link = new Group();
  private readonly rod = new Group();
  private readonly stalks = new InstancedMesh<BufferGeometry>(this.cube, this.finish, 186);
  private readonly stems: Group[] = [];
  private readonly grain = new Group();
  private readonly reel = new Group();
  private readonly hoppers = [new Group(), new Group(), new Group()];
  private readonly clock = uniform(0);
  private readonly p = point();
  private readonly q = point();
  private readonly readings = {
    billLift: null as number | null,
    pumpRotation: null as number | null,
    pumpStroke: null as number | null,
    grainSway: null as number | null,
    reelAngle: null as number | null,
    hopperTravel: null as number | null,
  };
  static async load(course: Course) {
    const results = await Promise.allSettled(
      ['crops', 'barn', 'machinery', 'clouds', 'butte', 'ridges'].map((k) =>
        new TextureLoader().loadAsync('courses/palouse-' + k + '.webp'),
      ),
    );
    const images = results.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : [])),
      failed = results.find((r) => r.status === 'rejected');
    if (failed) {
      for (const t of images) t.dispose();
      throw failed.reason;
    }
    return new PalouseHarvest(course, images);
  }
  private paint(c: number) {
    let m = this.paints.get(c);
    if (!m) {
      m = new MeshBasicMaterial({ color: c });
      this.paints.set(c, m);
    }
    return m;
  }
  private box(
    parent: Group,
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
  ) {
    const m = new Mesh(this.cube, this.paint(color));
    m.position.set(x, y, z);
    m.scale.set(w, h, d);
    parent.add(m);
    return m;
  }
  private axle(
    parent: Group,
    color: number,
    x: number,
    y: number,
    z: number,
    r: number,
    width: number,
  ) {
    const m = new Mesh(this.round, this.paint(color));
    m.position.set(x, y, z);
    m.scale.set(r, width, r);
    m.rotation.z = Math.PI / 2;
    parent.add(m);
    return m;
  }
  // Bake the rigid pieces of each moving assembly once. Even the louvres and
  // spokes turn as one draw call. Child groups keep their own pivots.
  private combineParts(group: Group) {
    const parts: BufferGeometry[] = [];
    for (const m of [...group.children]) {
      if (!(m instanceof Mesh) || !(m.material instanceof MeshBasicMaterial)) continue;
      m.updateMatrix();
      const source: BufferGeometry = m.geometry;
      const shape = source.index ? source.toNonIndexed() : source.clone();
      shape.applyMatrix4(m.matrix);
      shape.deleteAttribute('normal');
      shape.deleteAttribute('uv');
      const rgb = new Float32Array(shape.getAttribute('position').count * 3);
      for (let i = 0; i < rgb.length; i += 3) m.material.color.toArray(rgb, i);
      shape.setAttribute('color', new BufferAttribute(rgb, 3));
      parts.push(shape);
      group.remove(m);
    }
    const result = mergeGeometries(parts);
    for (const part of parts) part.dispose();
    this.geo.add(result);
    group.add(new Mesh(result, this.finish));
    return result;
  }
  private place(group: Group, d: number, lane: number, height: number, turn = 0) {
    const p = this.course.place(d, lane, this.p);
    group.position.set(p.x, p.y + height, p.z);
    group.rotation.y = p.heading + turn;
    this.root.add(group);
  }
  private oval(
    group: Group,
    c: number,
    x: number,
    y: number,
    z: number,
    rx: number,
    ry: number,
    rz: number,
  ) {
    const m = new Mesh(this.globe, this.paint(c));
    m.position.set(x, y, z);
    m.scale.set(rx, ry, rz);
    group.add(m);
    return m;
  }
  private panel(group: Group, c: number, a: XYZ, b: XYZ, d: XYZ, e: XYZ) {
    const shape = new BufferGeometry();
    shape.setAttribute(
      'position',
      new Float32BufferAttribute([...a, ...b, ...d, ...a, ...d, ...e], 3),
    );
    this.geo.add(shape);
    const m = new Mesh(shape, this.paint(c));
    group.add(m);
    return m;
  }
  private meadowlark() {
    // The silhouette is a little larger than life so the bill reads from the bike.
    this.place(this.bird, 84, 4.9, 1.6, -0.89);
    this.bird.scale.setScalar(1.59);
    const yellow = 0xffc40a,
      black = 0x26202a,
      brown = 0x7e5030;
    for (const side of [-1, 1]) {
      this.box(this.bird, 0x935636, side * 0.041, 0.046, 0, 0.012, 0.11, 0.012).rotation.x = -0.24;
      this.box(this.bird, 0x64351d, side * 0.041, 0.009, 0.018, 0.015, 0.018, 0.078);
      this.oval(this.bird, brown, side * 0.025, 0.124, -0.151, 0.049, 0.021, 0.125).rotation.x =
        -0.23;
    }
    this.oval(this.bird, 0x8c5d36, 0, 0.161, -0.006, 0.096, 0.098, 0.17).rotation.x = -0.43;
    this.oval(this.bird, yellow, 0, 0.169, 0.058, 0.084, 0.102, 0.114).rotation.x = -0.46;
    for (const side of [-1, 1]) {
      this.oval(this.bird, 0x4b3226, side * 0.08, 0.162, -0.038, 0.034, 0.059, 0.133).rotation.x =
        -0.43;
      for (let i = 0; i < 4; i++) {
        this.oval(
          this.bird,
          0xb4874e,
          side * 0.108,
          0.167 + i * 0.01,
          -0.09 + i * 0.032,
          0.009,
          0.016,
          0.038,
        ).rotation.x = 0.17;
      }
      this.box(this.bird, black, side * 0.035, 0.191, 0.146, 0.096, 0.035, 0.033).rotation.z =
        side * 0.66;
    }
    this.head.position.set(0, 0.23, 0.088);
    this.bird.add(this.head);
    this.oval(this.head, brown, 0, 0.06, 0.03, 0.076, 0.074, 0.084);
    this.oval(this.head, yellow, 0, 0.019, 0.067, 0.069, 0.052, 0.072);
    this.oval(this.head, 0xe7c588, 0, 0.127, 0.028, 0.013, 0.012, 0.036);
    for (const side of [-1, 1]) {
      this.oval(this.head, 0xffe9a4, side * 0.057, 0.093, 0.047, 0.017, 0.015, 0.065);
      this.oval(this.head, black, side * 0.068, 0.075, 0.061, 0.014, 0.014, 0.033);
      this.oval(this.head, 0xffffff, side * 0.081, 0.08, 0.064, 0.003, 0.003, 0.004);
    }
    this.bill.position.set(0, 0.054, 0.094);
    this.head.add(this.bill);
    const beak = new CylinderGeometry(0.002, 0.016, 0.115, 7);
    this.geo.add(beak);
    for (const upper of [true, false]) {
      const m = new Mesh(beak, this.paint(upper ? black : 0xd3923e));
      m.rotation.x = Math.PI * 0.5;
      m.position.set(0, upper ? 0.063 : -0.009, upper ? 0.144 : 0.049);
      (upper ? this.head : this.bill).add(m);
    }
    for (const part of [this.bird, this.head, this.bill]) this.combineParts(part);
  }
  private windPump() {
    // The head bearing and valve sleeve are part of the baked water tower.
    this.place(this.pump, 2788, -8.1, 8.34);
    this.pump.add(this.fan, this.rod, this.link);
    this.fan.position.z = 0.69;
    const steel = 0x434b61;
    for (let i = 0; i < 18; i++) {
      const a = (i * 2 * Math.PI) / 18;
      const blade = this.panel(
        this.fan,
        i % 2 === 0 ? 0xafc0cf : 0x7688a3,
        [-0.046, 0.48, -0.06],
        [0.069, 0.48, 0.054],
        [0.254, 1.62, 0.14],
        [-0.254, 1.62, -0.12],
      );
      blade.rotation.z = a;
      this.panel(
        this.fan,
        0xbd3425,
        [-0.236, 1.527, -0.1],
        [0.236, 1.527, 0.149],
        [0.254, 1.62, 0.151],
        [-0.254, 1.62, -0.11],
      ).rotation.z = a;
      const seam = this.panel(
        this.fan,
        0x5d6981,
        [-0.047, 0.48, -0.053],
        [-0.022, 0.48, -0.033],
        [-0.208, 1.62, -0.09],
        [-0.245, 1.62, -0.112],
      );
      seam.rotation.z = a;
      if (i % 3 === 0) {
        const arm = this.box(
          this.fan,
          steel,
          -0.747 * Math.sin(a),
          0.747 * Math.cos(a),
          -0.088,
          0.056,
          1.494,
          0.065,
        );
        arm.rotation.z = a;
      }
    }
    for (const r of [0.49, 1.39]) {
      const ring = new TorusGeometry(r, 0.024, 5, 36);
      this.geo.add(ring);
      const band = new Mesh(ring, this.paint(steel));
      band.position.z = 0.12;
      this.fan.add(band);
    }
    this.oval(this.fan, 0x902f16, 0, 0, 0.076, 0.18, 0.18, 0.091);
    this.box(this.fan, steel, 0, 0.11, 0.165, 0.067, 0.23, 0.048);
    this.oval(this.fan, 0xd97939, 0, 0.22, 0.173, 0.06, 0.061, 0.048);
    this.combineParts(this.fan);
    this.box(this.link, 0x9a3e24, 0, -0.47, 0, 0.077, 0.94, 0.067);
    this.box(this.rod, 0xb5c3cb, 0, -3.33, 0, 0.082, 6.66, 0.076);
    this.box(this.rod, steel, 0, -0.07, 0, 0.19, 0.16, 0.15);
  }
  private harvestWind() {
    const bunch = new Group();
    for (let i = 0; i < 12; i++) {
      const x = 0.117 * Math.sin(i * 1.7),
        z = 0.116 * Math.cos(i * 2.73),
        h = 0.721 + 0.23 * (0.5 + 0.5 * Math.sin(4 * i));
      this.panel(
        bunch,
        0xb47a2a,
        [x - 0.004, 0, z],
        [x + 0.004, 0, z],
        [x + 0.006, h, z],
        [x - 0.005, h, z],
      );
      const gold = i % 2 === 1 ? 0xeaa832 : 0xffd968;
      this.panel(
        bunch,
        gold,
        [x - 0.021, h, z],
        [x + 0.018, h, z],
        [x + 0.066, h + 0.166, z],
        [x + 0.027, h + 0.166, z],
      );
      this.panel(
        bunch,
        gold,
        [x, h, z - 0.018],
        [x, h, z + 0.018],
        [x + 0.048, h + 0.162, z + 0.018],
        [x + 0.048, h + 0.162, z - 0.018],
      );
      for (const side of [-1, 1]) {
        const top = x + 0.084 + side * 0.038;
        this.panel(
          bunch,
          0xffdf83,
          [x + 0.047, h + 0.15, z],
          [x + 0.054, h + 0.15, z],
          [top + 0.004, h + 0.234, z],
          [top, h + 0.234, z],
        );
        this.panel(
          bunch,
          0xbd8a2f,
          [x, h * 0.46, z],
          [x + side * 0.019, h * 0.53, z],
          [x + side * 0.14, h * 0.81, z],
          [x + side * 0.082, h * 0.743, z],
        );
      }
    }
    const shape = this.combineParts(bunch);
    this.stalks.geometry = shape;
    this.stalks.frustumCulled = false;
    this.stalks.instanceMatrix.setUsage(DynamicDrawUsage);
    for (let i = 0; i < this.stalks.count; i++) {
      const edge = i % 2 === 0;
      const stalk = new Group();
      const s = 78 + (i % 62) * 0.369;
      const p = this.course.place(
        s,
        (edge ? 1 : -1) * (4.94 + Math.floor(i / 62) * 0.39 + 0.15 * Math.sin(i * 1.84)),
        this.p,
      );
      stalk.position.set(p.x, p.y - 0.165, p.z);
      stalk.scale.setScalar(0.966 + 0.21 * Math.sin(i * 4));
      stalk.rotation.y = p.heading;
      this.stems.push(stalk);
    }
    this.grain.add(this.stalks);
  }
  private sway(time: number) {
    let first = 0;
    for (let i = 0; i < this.stems.length; i++) {
      const m = this.stems[i]!;
      m.rotation.z = 0.1 + 0.103 * Math.sin(time * 1.8 - 0.13 * (i % 62));
      if (i === 0) first = m.rotation.z;
      m.updateMatrix();
      this.stalks.setMatrixAt(i, m.matrix);
    }
    this.stalks.instanceMatrix.needsUpdate = true;
    return first;
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    for (const t of textures) {
      t.flipY = false;
      t.colorSpace = SRGBColorSpace;
    }
    const [crops, barn, machinery, cloud, butte, ridges] = textures;
    this.materials.ButteView.map = butte!;
    this.materials.PalouseOverlook.map = ridges!;
    // Warm grain, green straw and a darker windbreak occupy separate thirds.
    // Tint the pale fringe as well as the ears when the leaves shrink into a mip.
    const plant = texture(crops!, uv());
    const straw = uv().x.smoothstep(0.331, 0.335);
    const tree = uv().x.smoothstep(0.665, 0.668);
    const hue = mix(
      mix(vec3(0.97, 0.576, 0.19), vec3(0.536, 0.69, 0.236), straw),
      vec3(0.42, 0.56, 0.436),
      tree,
    );
    this.materials.PalouseCrops.colorNode = plant.rgb.mul(hue);
    this.materials.PalouseCrops.opacityNode = plant.a;
    this.materials.WhitmanBarn.map = barn!;
    this.materials.PalouseMachines.map = machinery!;
    const cumulus = texture(cloud!, uv());
    const haze = positionWorld.distance(cameraPosition).smoothstep(89, 198);
    this.materials.WheatClouds.colorNode = cumulus.rgb.mul(0.71).add(vec3(0.47, 0.378, 0.319));
    this.materials.WheatClouds.opacityNode = cumulus.a
      .smoothstep(0.44, 0.89)
      .mul(cumulus.r.smoothstep(0.011, 0.14))
      .mul(haze)
      .mul(0.72);
    // Vary the spacing as rows run over the crests. Fade the small furrows
    // with distance so they do not turn into horizontal lines on the horizon.
    const contour = positionWorld.y
      .mul(0.41)
      .add(positionWorld.x.mul(0.094))
      .add(positionWorld.z.mul(0.12))
      .add(sin(positionWorld.x.mul(0.027).add(positionWorld.z.mul(0.065))).mul(0.49));
    const swath = sin(contour).smoothstep(-0.1, 0.19).mul(0.159).add(0.838);
    const distance = positionWorld.distance(cameraPosition);
    const near = distance.smoothstep(19, 112).oneMinus();
    const rows = sin(contour.mul(15)).mul(near).mul(0.076).add(0.98);
    const shadow = sin(
      positionWorld.x.mul(0.024).add(positionWorld.z.mul(0.029)).add(this.clock.mul(0.038)),
    )
      .add(sin(positionWorld.y.mul(0.141)).mul(0.32))
      .smoothstep(0.21, 0.89);
    this.materials.LoessFields.colorNode = vertexColor()
      .rgb.mul(swath)
      .mul(rows)
      .mul(shadow.mul(-0.31).add(1.06));
    const tarmac = sin(positionWorld.x.mul(23).add(positionWorld.z.mul(39)))
      .mul(sin(positionWorld.z.mul(28).add(positionWorld.x.mul(6.3))))
      .add(sin(positionWorld.x.mul(53).sub(positionWorld.z.mul(41))).mul(0.45));
    this.materials.PalouseLanes.colorNode = vertexColor().rgb.mul(
      tarmac.mul(0.106).mul(distance.smoothstep(7, 26).oneMinus()).add(0.99),
    );
    this.harvestWind();
    this.meadowlark();
    this.windPump();
    // The reel bars, spokes and axle turn together at the head of the parked machine.
    this.axle(this.reel, 0x65513c, 0, 0, 0, 0.094, 4.36);
    for (let i = 0; i < 6; i++) {
      const a = (i * Math.PI) / 3,
        y = 0.69 * Math.cos(a),
        z = 0.69 * Math.sin(a);
      this.box(this.reel, 0x927341, 0, y, z, 4.32, 0.058, 0.064);
      for (const x of [-2, 0, 2])
        this.box(this.reel, 0x755f39, x, y * 0.5, z * 0.5, 0.052, 0.71, 0.054).rotation.x = a;
    }
    const turnout = course.place(5515, 12.45, this.p);
    const header = new Group();
    header.position.set(turnout.x, turnout.y + 0.91, turnout.z);
    header.rotation.y = turnout.heading + 0.57;
    header.add(this.reel);
    for (const [idx, g] of this.hoppers.entries()) {
      const body = idx === 1 ? 0xa89578 : 0x9a9c91;
      this.box(g, 0x545751, 0, 1.0, 0, 2.39, 0.32, 9.16);
      this.box(g, body, 0, 2.47, 0, 2.62, 2.17, 8.92);
      this.box(g, 0x777c73, 0, 3.62, 0, 2.73, 0.14, 8.99);
      for (const z of [-2.82, 0, 2.82]) {
        this.box(g, 0x898c80, 0, 1.36, z, 1.56, 0.79, 2.16);
        this.box(g, 0x7c8076, 0, 3.76, z, 1.38, 0.17, 1.87);
      }
      for (const z of [-3.64, -2.73, 2.73, 3.64])
        for (const side of [-1, 1]) this.axle(g, 0x4c504a, side * 0.78, 0.56, z, 0.4, 0.21);
      for (const side of [-1, 1])
        for (let z = -4; z <= 4; z++)
          this.box(g, 0xabaa9c, side * 1.32, 2.48, z, 0.065, 2.08, 0.085);
    }
    this.root.add(this.grain, header, ...this.hoppers);
  }
  update(metres: number, time: number) {
    this.clock.value = time;
    this.grain.visible = this.bird.visible = metres < 266;
    this.readings.grainSway = this.grain.visible ? this.sway(time) : null;
    const song = 0.5 + 0.5 * Math.sin(1.76 * time);
    this.head.rotation.x = -0.19 - 0.57 * song;
    this.bill.rotation.x = 0.045 + song * (0.24 + 0.195 * Math.sin(14 * time));
    this.readings.billLift = this.bird.visible ? this.bill.rotation.x : null;

    this.pump.visible = Math.abs(metres - 2788) < 288;
    this.fan.rotation.z = time * 0.87;
    // A fixed-length connecting link joins the moving pin to the vertical slider.
    const x = -0.22 * Math.sin(this.fan.rotation.z),
      y = 0.22 * Math.cos(this.fan.rotation.z);
    this.link.position.set(x, y, 0.863);
    this.link.rotation.z = -Math.asin(x / 0.94);
    this.rod.position.set(0, y - Math.sqrt(0.94 * 0.94 - x * x), 0.863);
    this.readings.pumpRotation = this.pump.visible ? this.fan.rotation.z : null;
    this.readings.pumpStroke = this.pump.visible ? this.rod.position.y : null;
    this.reel.visible = Math.abs(metres - 5515) < 230;
    this.reel.rotation.x = time * 0.88;
    this.readings.reelAngle = this.reel.visible ? this.reel.rotation.x : null;
    this.readings.hopperTravel = null;
    for (const [i, g] of this.hoppers.entries()) {
      g.visible = Math.abs(metres - 8300) < 270;
      if (!g.visible) continue;
      const station = 8286 + 24 * Math.sin(time * 0.045) + i * 10.1,
        p = this.course.place(station, -16.3, this.p);
      g.position.set(p.x, p.y - 0.1, p.z);
      g.rotation.y = p.heading;
      if (i === 0) this.readings.hopperTravel = g.position.x;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    for (const [station, target, lane, height] of views) {
      // Release each turn before the rider can overtake the focus and flip its bearing.
      const distance = metres - station;
      const falloff = Math.min(84, target - station - 5);
      if (distance <= -79 || distance >= falloff) continue;
      const t = distance < 0 ? 1 + distance / 79 : 1 - distance / falloff;
      const rider = this.course.place(metres, 1.48, this.p);
      const detail = this.course.place(target, lane, this.q);
      aimAtLandmark(camera, ahead, rider, detail, t * t * (3 - 2 * t), height, 2.12, 6, 19);
      return;
    }
  }
  report() {
    return this.readings;
  }
  dispose() {
    this.root.clear();
    this.finish.dispose();
    this.stalks.dispose();
    for (const x of [
      ...this.geo,
      ...this.paints.values(),
      ...Object.values(this.materials),
      ...this.textures,
    ])
      x.dispose();
  }
}
