import { aimAtLandmark } from './road-view';
import {
  BoxGeometry,
  CylinderGeometry,
  DoubleSide,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  Object3D,
  PlaneGeometry,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  BufferGeometry,
  type Texture,
  Vector3,
  Color,
  DynamicDrawUsage,
  TorusGeometry,
  Float32BufferAttribute,
  MeshLambertMaterial,
} from 'three/webgpu';
import { positionWorld, sin, vertexColor } from 'three/tsl';
import type { Course, CoursePlace } from './course';

type XYZ = [number, number, number];
const lapLength = 2645;
const views = [
  [80, 91, 0, 2.82],
  [430, 441, -11.7, 2.22],
  [890, 911, -12, 1.65],
  [1320, 1348, 5.7, 1.33],
  [1850, 1870, -33, 2.45],
  [2300, 2316, -13, 1.42],
] as const;
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });

export class ParkActivity {
  readonly root = new Group();
  readonly materials = {
    PlaygroundTrees: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.46 }),
    ParkFamilies: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.43 }),
    ParkSign: new MeshBasicMaterial({ side: DoubleSide }),
    ParkLawn: new MeshBasicNodeMaterial({ side: DoubleSide }),
    ParkAsphalt: new MeshBasicNodeMaterial({ side: DoubleSide }),
  };
  private readonly box = new BoxGeometry();
  private readonly wheel = new CylinderGeometry(1, 1, 1, 14);
  private readonly drop = new SphereGeometry(1, 7, 5);
  private readonly shapes = new Set<BufferGeometry>([this.box, this.wheel, this.drop]);
  private readonly paints = new Map<number, MeshBasicMaterial>();
  private readonly swing = new Group();
  private readonly spray = new Group();
  private readonly fountain = new Group();
  private readonly stroller = new Group();
  private readonly scooter = new Group();
  private readonly transform = new Object3D();
  private readonly jets: InstancedMesh;
  private readonly plume: InstancedMesh;
  private readonly p = point();
  private readonly target = point();
  private readonly readings = {
    parkStation: 0,
    pinwheelAngle: null as number | null,
    roundaboutAngle: null as number | null,
    swingAngle: null as number | null,
    sprayHeight: null as number | null,
    strollerTravel: null as number | null,
  };

  static async load(course: Course) {
    const loader = new TextureLoader();
    const results = await Promise.allSettled(
      ['canopy', 'families', 'sign'].map((n) =>
        loader.loadAsync('courses/playground-' + n + '.webp'),
      ),
    );
    const textures = results.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    const fail = results.find((r) => r.status === 'rejected');
    if (fail) {
      for (const t of textures) t.dispose();
      throw fail.reason;
    }
    return new ParkActivity(course, textures);
  }
  private readonly cloth = new MeshLambertMaterial({ side: DoubleSide });
  private readonly actors = new Group();
  private readonly parts: { shape: BufferGeometry; node: Group; tint: Color }[] = [];
  private readonly batches: {
    mesh: InstancedMesh;
    parts: { actor: Object3D; node: Group; tint: Color }[];
  }[] = [];

  private pose(
    parent: Group,
    tint: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    shape: BufferGeometry = this.drop,
  ) {
    const node = new Group();
    node.position.set(x, y, z);
    node.scale.set(w, h, d);
    parent.add(node);
    this.parts.push({ node, tint: new Color(tint), shape });
    return node;
  }

  private batchParts() {
    for (const shape of new Set(this.parts.map((part) => part.shape))) {
      const parts = this.parts
        .filter((part) => part.shape === shape)
        .map(({ node, tint }) => {
          let actor: Object3D = node;
          while (actor.parent && actor.parent !== this.actors) actor = actor.parent;
          return { actor, node, tint };
        });
      const mesh = new InstancedMesh(shape, this.cloth, parts.length);
      mesh.setColorAt(0, parts[0]!.tint);
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      // Actors move between different sections of the route. Cull each at its
      // home station below, independently of the batch's initial bounds.
      mesh.frustumCulled = false;
      this.root.add(mesh);
      this.batches.push({ mesh, parts });
    }
    this.parts.length = 0;
  }

  private drawVisitors() {
    for (const actor of this.actors.children) if (actor.visible) actor.updateMatrixWorld();
    for (const { mesh, parts } of this.batches) {
      let n = 0;
      for (const { actor, node, tint } of parts) {
        if (!actor.visible) continue;
        mesh.setMatrixAt(n, node.matrixWorld);
        mesh.setColorAt(n++, tint);
      }
      mesh.count = n;
      mesh.visible = n > 0;
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    }
  }

  private readonly flowers = [new Group(), new Group()] as const;
  private readonly roundabout = new Group();
  private readonly ring = new TorusGeometry(1, 0.072, 5, 24);
  private readonly round = new CylinderGeometry(1, 1, 1, 32);
  private readonly petal = new BufferGeometry();

  private anchor(parent: Group, x: number, y: number, z: number) {
    const node = new Group();
    node.position.set(x, y, z);
    parent.add(node);
    return node;
  }

  private link(parent: Group, c: number, a: XYZ, b: XYZ, r: number) {
    const dir = new Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    const stick = this.pose(
      parent,
      c,
      (a[0] + b[0]) / 2,
      (a[1] + b[1]) / 2,
      (a[2] + b[2]) / 2,
      r,
      dir.length(),
      r,
      this.box,
    );
    stick.quaternion.setFromUnitVectors(this.up, dir.normalize());
    return stick;
  }
  private readonly up = new Vector3(0, 1, 0);

  private buildEquipment() {
    // The two creased halves catch the sun at different angles.
    this.petal.setAttribute(
      'position',
      new Float32BufferAttribute(
        [
          0, 0.08, 0.01, -0.18, 0.57, -0.06, 0.12, 1.19, 0.05, 0.36, 1.04, 0.09, 0.26, 0.56, 0.04,
          0.12, 0.64, 0.21,
        ],
        3,
      ),
    );
    this.petal.setIndex([0, 5, 1, 1, 5, 2, 2, 5, 3, 3, 5, 4, 4, 5, 0]);
    this.petal.computeVertexNormals();
    const blue = 0x0b689e,
      yellow = 0xffc01c,
      red = 0xe83837,
      green = 0x14b898,
      iron = 0x163540;
    for (const [i, flower] of this.flowers.entries()) {
      this.fixed(flower, 84.38, i === 0 ? -5.39 : 5.39, 2.94);
      for (let j = 0; j < 10; j++) {
        const hue = [red, 0xff7025, yellow, green, blue][j % 5]!;
        this.pose(flower, hue, 0, 0, 0.19, 1, 1, 1, this.petal).rotation.z = (j * Math.PI) / 5;
      }
      this.pose(flower, iron, 0, 0, 0.225, 0.278, 0.278, 0.125);
      this.pose(flower, yellow, 0, 0, 0.323, 0.223, 0.223, 0.128);
      this.actors.add(flower);
    }

    const seat = this.anchor(this.swing, 0, -2.54, 0);
    this.fixed(this.swing, 437, -7.25, 3.3);
    this.pose(seat, blue, 0, 0, 0, 0.849, 0.849, 1.5, this.ring).rotation.x = Math.PI / 2;
    for (const side of [-1, 1]) {
      for (const end of [-1, 1]) {
        this.link(seat, iron, [side * 0.56, 0, end * 0.636], [0, 2.54, end * 0.67], 0.039);
        this.pose(seat, yellow, side * 0.56, 0, end * 0.636, 0.105, 0.09, 0.106);
      }
    }
    for (let i = -5; i <= 5; i++) {
      const x = i * 0.14;
      const half = Math.sqrt(0.849 ** 2 - x * x);
      const sag = -0.11 * (1 - x * x);
      for (const end of [-half, half]) {
        this.link(seat, iron, [x, sag, 0], [x, 0, end], 0.037);
        this.link(seat, iron, [0, sag, x], [end, 0, x], 0.037);
      }
    }

    this.fixed(this.roundabout, 433, -11.56, 0.142);
    const deck = this.roundabout;
    this.pose(deck, green, 0, 0, 0, 1.56, 0.107, 1.56, this.round);
    this.pose(deck, yellow, 0, 0.054, 0, 0.54, 0.057, 0.54, this.round);
    this.pose(deck, blue, 0, 0.451, 0, 0.09, 0.87, 0.09, this.wheel);
    this.pose(deck, red, 0, 0.89, 0, 0.26, 0.095, 0.26, this.wheel);
    for (let j = 0; j < 3; j++) {
      const bay = this.anchor(deck, 0, 0, 0);
      const c = [red, blue, yellow][j]!;
      bay.rotation.y = (j * 2 * Math.PI) / 3;
      for (let i = 0; i < 15; i++) {
        const a = (i - 7) * 0.079;
        this.pose(
          bay,
          c,
          1.39 * Math.sin(a),
          0.065,
          1.39 * Math.cos(a),
          0.18,
          0.024,
          0.195,
          this.box,
        ).rotation.y = a;
      }
      for (const x of [-0.45, 0.45]) {
        this.link(bay, c, [x, 0.06, 1.11], [x, 0.75, 1.11], 0.085);
        this.link(bay, c, [x, 0.75, 1.11], [0.8 * x, 0.88, 1.11], 0.085);
      }
      this.link(bay, c, [-0.36, 0.88, 1.11], [0.36, 0.88, 1.11], 0.086);
      if (j === 0) this.pose(bay, blue, 0, 0.39, 1.1, 0.91, 0.115, 0.47, this.box);
    }
    this.actors.add(deck, this.swing);
  }

  private play(d: number, time: number) {
    for (const [i, flower] of this.flowers.entries()) {
      flower.visible = d < 201 || d > lapLength - 48;
      if (flower.visible)
        flower.rotation.z = (time * 0.92 + 0.27 * Math.sin(time * 1.24)) * (i === 0 ? 1 : -1);
    }
    this.readings.pinwheelAngle = this.flowers[0].visible ? this.flowers[0].rotation.z : null;
    this.roundabout.visible = this.swing.visible = Math.abs(d - 437) < 125;
    if (this.swing.visible) {
      // One rigid basket about the line through the two upper bearings.
      this.swing.rotation.z = 0.39 * Math.sin(time * Math.sqrt(9.81 / 2.54));
      this.roundabout.rotation.y = 0.51 * time + 0.1 * Math.sin(time * 0.81);
    }
    this.readings.swingAngle = this.swing.visible ? this.swing.rotation.z : null;
    this.readings.roundaboutAngle = this.roundabout.visible ? this.roundabout.rotation.y : null;
  }
  private paint(color: number) {
    let material = this.paints.get(color);
    if (!material) {
      material = new MeshBasicMaterial({ color, side: DoubleSide });
      this.paints.set(color, material);
    }
    return material;
  }
  private part(
    parent: Group,
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    shape: BufferGeometry = this.box,
  ) {
    const mesh = new Mesh(shape, this.paint(color));
    mesh.position.set(x, y, z);
    mesh.scale.set(w, h, d);
    parent.add(mesh);
    return mesh;
  }
  private fixed(group: Group, distance: number, lane: number, up = 0) {
    const p = this.course.place(distance, lane, this.p);
    group.position.set(p.x, p.y + up, p.z);
    group.rotation.y = p.heading;
  }
  private figure(group: Group, index: number, width: number, height: number, x: number, z: number) {
    const geometry = new PlaneGeometry(width, height),
      uv = geometry.getAttribute('uv');
    const col = index % 4,
      row = Math.floor(index / 4);
    for (let i = 0; i < uv.count; i++)
      uv.setXY(i, (col + uv.getX(i)) / 4, (row + 1 - uv.getY(i)) / 2);
    this.shapes.add(geometry);
    const mesh = new Mesh(geometry, this.materials.ParkFamilies);
    mesh.position.set(x, height * 0.5, z);
    group.add(mesh);
    return mesh;
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    for (const t of textures) {
      t.flipY = false;
      t.colorSpace = SRGBColorSpace;
    }
    this.materials.PlaygroundTrees.map = textures[0]!;
    this.materials.PlaygroundTrees.color.setHex(0xbbd3a5);
    this.materials.ParkFamilies.map = textures[1]!;
    this.materials.ParkSign.map = textures[2]!;
    const canopy = sin(positionWorld.x.mul(0.33).add(sin(positionWorld.z.mul(0.71)).mul(2.5))).add(
      sin(positionWorld.z.mul(0.27).add(positionWorld.x.mul(0.32))),
    );
    const light = canopy.smoothstep(-0.41, 0.48).mul(0.48).add(0.56);
    const grit = sin(positionWorld.x.mul(83).add(positionWorld.z.mul(131)))
      .mul(0.036)
      .add(0.96);
    const mow = sin(positionWorld.x.mul(0.72).add(positionWorld.z.mul(0.58)))
      .mul(0.034)
      .add(0.98);
    this.materials.ParkLawn.colorNode = vertexColor()
      .rgb.mul(mow)
      .mul(grit)
      .mul(light.mul(0.53).add(0.5));
    this.materials.ParkAsphalt.colorNode = vertexColor().rgb.mul(light).mul(grit);
    this.buildEquipment();
    this.batchParts();
    this.fixed(this.spray, 911, -14);
    this.fixed(this.fountain, 1870, -33);
    this.jets = new InstancedMesh(this.drop, this.paint(0xaedbe3), 8 * 9);
    this.plume = new InstancedMesh(this.drop, this.paint(0xb8d9df), 12 * 10);
    // Spray stays inside each basin across the full cycle.
    this.jets.frustumCulled = false;
    this.plume.frustumCulled = false;
    this.spray.add(this.jets);
    this.fountain.add(this.plume);
    for (const x of [-0.39, 0.39])
      for (const z of [-0.57, 0.48]) {
        const tyre = this.part(this.stroller, 0x383f40, x, 0.18, z, 0.17, 0.09, 0.17, this.wheel);
        tyre.rotation.z = Math.PI / 2;
        const hub = this.part(this.stroller, 0x939897, x, 0.18, z, 0.074, 0.105, 0.074, this.wheel);
        hub.rotation.z = Math.PI / 2;
        const strut = this.part(this.stroller, 0x687575, x, 0.42, z * 0.52, 0.056, 0.64, 0.056);
        strut.rotation.x = Math.sign(z) * 0.64;
      }
    this.part(this.stroller, 0x356c73, 0, 0.66, -0.04, 0.72, 0.28, 0.97);
    const hood = this.part(this.stroller, 0x478b8f, 0, 0.94, 0.24, 0.42, 0.35, 0.45, this.drop);
    hood.rotation.x = -0.23;
    for (const x of [-0.34, 0.34])
      this.part(this.stroller, 0x586362, x, 0.94, 0.58, 0.045, 0.66, 0.05).rotation.x = 0.48;
    this.part(this.stroller, 0x4e5555, 0, 1.22, 0.75, 0.74, 0.054, 0.063);
    this.figure(this.stroller, 1, 1.02, 1.74, 0, 1.09).rotation.y = -0.76;
    this.figure(this.scooter, 2, 1.3, 1.26, 0, 0).rotation.y = -0.56;
    this.root.add(this.spray, this.fountain, this.stroller, this.scooter);
  }
  private droplets(
    batch: InstancedMesh,
    count: number,
    steps: number,
    time: number,
    central: boolean,
  ) {
    for (let i = 0; i < count; i++) {
      const dir = (i * 2 * Math.PI) / count;
      for (let j = 0; j < steps; j++) {
        const age = (time * (central ? 0.62 : 0.87) + j / steps + i * 0.113) % 1;
        const height = (central ? 6.2 : 1.9 + 0.48 * Math.sin(time + i)) * (4 * age * (1 - age));
        this.transform.position.set(
          central ? Math.sin(dir) * age * 5.4 : ((i % 4) - 1.5) * 1.48 + age * 0.75,
          height + 0.14,
          central ? Math.cos(dir) * age * 5.4 : (Math.floor(i / 4) - 0.5) * 1.6 + age * 0.32,
        );
        this.transform.scale.set(
          central ? 0.18 : 0.09,
          central ? 0.46 : 0.25,
          central ? 0.18 : 0.09,
        );
        this.transform.updateMatrix();
        batch.setMatrixAt(i * steps + j, this.transform.matrix);
        if (!central && i === 0 && j === 0) this.readings.sprayHeight = height;
      }
    }
    batch.instanceMatrix.needsUpdate = true;
  }
  update(metres: number, time: number) {
    const d = ((metres % lapLength) + lapLength) % lapLength;
    this.readings.parkStation = d;
    this.play(d, time);
    this.spray.visible = Math.abs(d - 911) < 115;
    this.fountain.visible = Math.abs(d - 1880) < 150;
    this.stroller.visible = this.scooter.visible = Math.abs(d - 1320) < 110;
    this.readings.sprayHeight = this.readings.strollerTravel = null;
    this.drawVisitors();
    if (this.spray.visible) this.droplets(this.jets, 8, 9, time, false);
    if (this.fountain.visible) this.droplets(this.plume, 12, 10, time, true);
    if (this.stroller.visible) {
      const phase = time * 0.11,
        distance = 1348 + 3.6 * Math.sin(phase);
      this.fixed(this.stroller, distance, 5.61);
      this.stroller.rotation.y += Math.cos(phase) < 0 ? Math.PI : 0;
      this.readings.strollerTravel = this.stroller.position.x;
      this.fixed(this.scooter, 1353 + 4.7 * Math.sin(phase + 0.7), 6.75);
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    const d = ((metres % lapLength) + lapLength) % lapLength;
    for (const [station, destination, side, up] of views) {
      const offset = d - station;
      if (offset <= -70 || offset >= 61) continue;
      const t = Math.min(1, (70 + offset) / 51, 1 - offset / 61);
      const rider = this.course.place(metres, 0, this.p);
      const target = this.course.place(metres - d + destination, side, this.target);
      // Carry the gaze forward as the bike passes. Otherwise the stroller
      // can pull the camera around to face the rider on the next bend.
      const past = Math.max(0, offset);
      const advance = (past * past) / (past + 1.35);
      target.x -= advance * Math.sin(rider.heading);
      target.z -= advance * Math.cos(rider.heading);
      aimAtLandmark(camera, ahead, rider, target, t * t * (3 - 2 * t), up, 2.82, 5, 17);
      break;
    }
  }
  report() {
    return this.readings;
  }
  dispose() {
    this.root.clear();
    this.actors.clear();
    for (const { mesh } of this.batches) mesh.dispose();
    this.petal.dispose();
    this.ring.dispose();
    this.round.dispose();
    this.cloth.dispose();
    this.jets.dispose();
    this.plume.dispose();
    for (const x of [
      ...this.shapes,
      ...this.paints.values(),
      ...Object.values(this.materials),
      ...this.textures,
    ])
      x.dispose();
  }
}
