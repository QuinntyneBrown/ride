import {
  BoxGeometry,
  Color,
  CylinderGeometry,
  Group,
  InstancedMesh,
  MeshLambertMaterial,
  PlaneGeometry,
  Object3D,
  SphereGeometry,
  TorusGeometry,
  Vector3,
} from 'three/webgpu';
import type { Course } from './course';
import { plateauStops } from './giza-landmarks';

/** Saddled dromedaries and a two-wheeled horse cart at Panorama Point. Local +Z faces forward. */
export function gizaPanorama(course: Course) {
  const group = new Group(),
    actors = new Group();
  const shapes = {
    hide: new SphereGeometry(1, 12, 8),
    rail: new CylinderGeometry(1, 1, 1, 8),
    cart: new BoxGeometry(1, 1, 1),
    rim: new TorusGeometry(1, 0.072, 6, 22),
  };
  type Shape = keyof typeof shapes;
  const parts: { node: Object3D; shape: Shape; colour: number }[] = [];
  const up = new Vector3(0, 1, 0),
    delta = new Vector3();
  function node(parent: Object3D, x: number, y: number, z: number) {
    const item = new Object3D();
    item.position.set(x, y, z);
    parent.add(item);
    return item;
  }
  function form(
    parent: Object3D,
    shape: Shape,
    colour: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    l: number,
  ) {
    const item = node(parent, x, y, z);
    item.scale.set(w, h, l);
    parts.push({ node: item, shape, colour });
    return item;
  }
  function rod(parent: Object3D, colour: number, from: number[], to: number[], r: number) {
    const [x, y, z] = from as [number, number, number],
      [u, v, w] = to as [number, number, number];
    const item = form(parent, 'rail', colour, (x + u) / 2, (y + v) / 2, (z + w) / 2, r, 1, r);
    delta.set(u - x, v - y, w - z);
    item.scale.y = delta.length();
    item.quaternion.setFromUnitVectors(up, delta.normalize());
    return item;
  }
  function rider(parent: Object3D, y: number, cloth: number) {
    const skin = 0xa67952;
    form(parent, 'hide', cloth, 0, y + 0.18, 0, 0.2, 0.32, 0.15);
    form(parent, 'hide', skin, 0, y + 0.61, 0.025, 0.113, 0.145, 0.111);
    form(parent, 'hide', 0xe2dbc5, 0, y + 0.7, 0, 0.124, 0.08, 0.13);
    for (const side of [-1, 1]) {
      form(parent, 'hide', 0x392829, side * 0.051, y + 0.622, 0.126, 0.014, 0.011, 0.012);
      form(parent, 'hide', 0x443931, side * 0.331, y - 0.536, 0.134, 0.074, 0.044, 0.145);
      rod(parent, 0x504840, [side * 0.17, y - 0.02, 0], [side * 0.31, y - 0.28, 0.18], 0.085);
      rod(parent, 0x504840, [side * 0.31, y - 0.28, 0.18], [side * 0.33, y - 0.54, 0.1], 0.065);
      rod(parent, cloth, [side * 0.17, y + 0.36, 0], [side * 0.24, y + 0.17, 0.14], 0.075);
      rod(parent, skin, [side * 0.24, y + 0.17, 0.14], [side * 0.14, y + 0.2, 0.35], 0.055);
    }
  }
  // All of the close-contact patches share one draw. Attach the centres to
  // scene nodes rather than to elapsed distance so wheel and hoof marks follow
  // the turn and the hooves settle back over the same patch on planting.
  const contactNodes: Object3D[] = [];
  function contact(parent: Object3D, x: number, z: number, width: number, length: number) {
    const pad = node(parent, x, 0.036, z);
    pad.scale.set(width, 1, length);
    contactNodes.push(pad);
    return pad;
  }
  const camelStations = [128, 1541, 6828, 6842, 6855, 6870, 6883];
  const camels = camelStations.map((distance, i) => {
    const root = node(actors, 0, 0, 0),
      hide = [0xb88650, 0xd0ae79, 0x9c6f48][i % 3]!;
    const seated = i === 3 || i === 5;
    const belly = seated ? 0.59 : 1.5;
    contact(root, 0, 0.102, seated ? 1.652 : 1.814, 3.14);
    form(root, 'hide', hide, 0, belly, 0, 0.42, 0.55, 1.03);
    form(root, 'hide', hide, 0, belly + 0.43, -0.14, 0.33, 0.52, 0.5);
    const neck = node(root, 0, belly + 0.01, 0.65);
    rod(neck, hide, [0, 0.08, 0], [0, 0.29, 0.53], 0.2);
    rod(neck, hide, [0, 0.26, 0.5], [0, 0.98, 0.67], 0.142);
    form(neck, 'hide', hide, 0, 1.0, 0.79, 0.15, 0.17, 0.27);
    form(neck, 'hide', 0xad835a, 0, 0.94, 1.04, 0.135, 0.095, 0.16);
    for (const side of [-1, 1]) {
      form(neck, 'hide', hide, side * 0.095, 1.15, 0.68, 0.045, 0.086, 0.05);
      form(neck, 'hide', 0x322722, side * 0.138, 1.04, 0.83, 0.024, 0.023, 0.031);
      for (const z of [-0.62, 0.66]) {
        const kneeZ = z + (seated ? 0.35 : 0.065);
        rod(
          root,
          hide,
          [side * 0.24, belly - 0.1, z],
          [side * 0.27, seated ? 0.15 : 0.69, kneeZ],
          0.1,
        );
        rod(
          root,
          hide,
          [side * 0.27, seated ? 0.15 : 0.69, kneeZ],
          [side * 0.29, 0.1, z + (seated ? -0.22 : 0.025)],
          0.06,
        );
        const padZ = z + (seated ? -0.175 : 0.08);
        form(root, 'hide', 0x6c523d, side * 0.29, 0.074, padZ, 0.082, 0.072, 0.14);
        contact(root, side * 0.29, padZ, 0.451, 0.64);
      }
    }
    const rug = form(
      root,
      'hide',
      i % 2 ? 0x973a2d : 0x315568,
      0,
      belly + 0.22,
      -0.3,
      0.438,
      0.35,
      0.54,
    );
    rug.rotation.x = 0.06;
    for (const z of [-0.58, -0.42, -0.16, 0.02])
      form(root, 'hide', 0xd7a958, 0, belly + 0.23, z, 0.438, 0.32, 0.045);
    if (!seated && i % 2 === 0) rider(root, belly + 0.74, 0x736c58);
    // Woven edging, three lozenges on each side and red wool tassels.
    for (const side of [-1, 1]) {
      rod(
        root,
        0x733925,
        [side * 0.423, belly + 0.219, -0.701],
        [side * 0.423, belly + 0.219, 0.048],
        0.035,
      );
      for (const z of [-0.541, -0.307, -0.07]) {
        form(
          root,
          'cart',
          0xe5cb85,
          side * 0.441,
          belly + 0.202,
          z,
          0.032,
          0.134,
          0.134,
        ).rotation.x = Math.PI * 0.25;
        form(
          root,
          'cart',
          i % 2 ? 0x20557f : 0xb83c28,
          side * 0.46,
          belly + 0.202,
          z,
          0.016,
          0.077,
          0.077,
        ).rotation.x = Math.PI * 0.25;
        form(root, 'hide', 0xaf3027, side * 0.421, belly + 0.047, z, 0.038, 0.105, 0.041);
      }
      if (!seated && i % 2 === 0) {
        rod(
          root,
          0x512e20,
          [side * 0.14, belly + 0.94, 0.342],
          [side * 0.152, belly + 0.692, 0.897],
          0.012,
        );
        rod(
          root,
          0x512e20,
          [side * 0.152, belly + 0.692, 0.897],
          [side * 0.139, belly + 0.818, 1.2],
          0.012,
        );
      }
      rod(neck, 0x77382c, [side * 0.144, 1.102, 0.781], [side * 0.122, 0.929, 1.048], 0.016);
      rod(neck, 0xd03427, [side * 0.122, 0.929, 1.048], [side * 0.145, 0.803, 0.553], 0.014);
    }
    const at = course.place(distance, i === 3 ? -12.7 : i % 2 ? 8.2 : -9.4);
    root.position.set(at.x, at.y - 0.25, at.z);
    root.rotation.y = at.heading + 1.65 + i * 0.29;
    return neck;
  });
  const cart = node(actors, 0, 0, 0),
    horse = node(cart, 0, 0, 1.93),
    hide = 0x79472e;
  form(horse, 'hide', hide, 0, 1.25, 0, 0.33, 0.43, 0.82);
  const neck = node(horse, 0, 1.28, 0.44);
  rod(neck, hide, [0, 0, 0], [0, 0.68, 0.3], 0.202);
  form(neck, 'hide', hide, 0, 0.69, 0.47, 0.13, 0.18, 0.28);
  form(neck, 'hide', 0x49332a, 0, 0.57, 0.69, 0.117, 0.1, 0.14);
  form(neck, 'hide', 0x392c26, 0, 0.41, 0.09, 0.12, 0.41, 0.105);
  for (const side of [-1, 1]) form(neck, 'hide', hide, side * 0.08, 0.87, 0.32, 0.04, 0.125, 0.05);
  // The hoof is planted in the world while the shaft and body keep going.
  // Re-express the planted point in today's axle frame before solving the joints.
  const radius = 8.4,
    axleZ = -0.43,
    tyre = 0.49 * 1.072,
    speed = 0.204;
  const legs: {
    x: number;
    z: number;
    delay: number;
    thigh: Object3D;
    shin: Object3D;
    muscle: Object3D;
    knee: Object3D;
    hoof: Object3D;
    shadow: Object3D;
  }[] = [];
  for (const side of [1, -1]) {
    for (const z of [1.86, 2.87]) {
      const x = side * 0.195;
      legs.push({
        x,
        z,
        delay: ((4 - legs.length) % 4) * 0.25,
        thigh: form(cart, 'rail', hide, x, 0.85, z + axleZ, 0.096, 1, 0.096),
        shin: form(cart, 'rail', 0x513932, x, 0.41, z + axleZ, 0.047, 1, 0.047),
        muscle: form(cart, 'hide', hide, x, 1.06, z + axleZ, 0.142, 0.255, 0.167),
        knee: form(cart, 'hide', hide, x, 0.625, z + axleZ, 0.066, 0.09, 0.084),
        shadow: contact(cart, x, z + axleZ, 0.35, 0.514),
        hoof: form(cart, 'hide', 0x362e29, x, 0.08, z + axleZ, 0.084, 0.08, 0.119),
      });
    }
    form(neck, 'hide', 0x151519, 0.116 * side, 0.736, 0.542, 0.024, 0.023, 0.022);
    form(neck, 'hide', 0x161219, 0.077 * side, 0.568, 0.794, 0.02, 0.028, 0.024);
    rod(neck, 0xb12923, [0.118 * side, 0.783, 0.419], [0.115 * side, 0.547, 0.702], 0.021);
    rod(horse, 0x301f1a, [side * 0.336, 1.179, 0.08], [side * 0.14, 1.656, 0.05], 0.046);
    rod(horse, 0xaa2920, [side * 0.325, 1.06, 0.34], [side * 0.183, 1.53, 0.528], 0.057);
    form(horse, 'hide', 0xe7b642, side * 0.335, 1.194, 0.35, 0.039, 0.057, 0.069);
  }
  const tail = node(horse, 0, 1.289, -0.758);
  form(tail, 'hide', 0x302526, 0, -0.354, -0.062, 0.095, 0.465, 0.116).rotation.x = 0.187;
  form(tail, 'hide', 0x372621, 0, -0.689, -0.124, 0.076, 0.244, 0.088);

  function between(
    part: Object3D,
    x: number,
    y: number,
    z: number,
    a: number,
    b: number,
    c: number,
  ) {
    part.position.set((x + a) * 0.5, (y + b) * 0.5, (z + c) * 0.5 + axleZ);
    delta.set(a - x, b - y, c - z);
    part.scale.y = delta.length();
    part.quaternion.setFromUnitVectors(up, delta.normalize());
  }
  function walk(time: number) {
    const period = 0.8,
      planted = 0.61;
    const step = (time / period) % 1,
      bodyRise = 0.028 * Math.sin(step * Math.PI * 4);
    const hipY = 1.16 + bodyRise;
    horse.position.y = bodyRise;
    neck.rotation.x = 0.048 * Math.sin(step * Math.PI * 2);
    tail.rotation.z = 0.187 * Math.sin(step * Math.PI * 2 - 0.37);
    for (const leg of legs) {
      const { x, z } = leg;
      const phase = (step + leg.delay) % 1;
      const swing = Math.max(0, (phase - planted) / (1 - planted));
      const advance = swing * swing * (3 - 2 * swing);
      // The outside legs take longer steps. Relative yaw is the difference
      // between now and the middle of this contact (or the next contact).
      const angle = speed * period * (planted * 0.5 - phase + advance);
      const c = Math.cos(angle),
        s = Math.sin(angle);
      const toeX = radius + (x - radius) * c + z * s,
        toeZ = (radius - x) * s + z * c;
      const toeY = 0.08 + 0.19 * Math.sin(Math.PI * swing) ** 2;
      leg.hoof.position.set(toeX, toeY, toeZ + axleZ);
      leg.hoof.rotation.y = angle;
      leg.shadow.position.set(toeX, 0.04, toeZ + axleZ);
      const shade = 1 - 4 * (toeY - 0.08);
      leg.shadow.scale.set(0.35 * shade, 1, 0.514 * shade);

      // Two fixed lengths meet in the plane of the leg. Knees bow forward,
      // hocks back. Keep the short transverse motion in the hip-to-hoof line.
      const dx = toeX - x,
        dy = toeY - hipY,
        dz = toeZ - z;
      const length2 = dx * dx + dy * dy + dz * dz;
      const along = (0.67 ** 2 - 0.59 ** 2 + length2) / (2 * length2);
      const bend =
        (z > 2.36 ? 1 : -1) *
        Math.sqrt(Math.max(0, 0.67 ** 2 - along * along * length2) / (dy * dy + dz * dz));
      const jx = x + along * dx,
        jy = hipY + along * dy + bend * dz,
        jz = z + along * dz - bend * dy;
      leg.knee.position.set(jx, jy, jz + axleZ);
      leg.muscle.position.set(
        x * 0.83 + jx * 0.17,
        hipY * 0.83 + jy * 0.17,
        z * 0.83 + jz * 0.17 + axleZ,
      );
      between(leg.thigh, x, hipY, z, jx, jy, jz);
      between(leg.shin, jx, jy, jz, toeX, toeY, toeZ);
    }
  }
  form(cart, 'cart', 0x365d55, 0, 0.68, -0.4, 1.12, 0.15, 1.36);
  form(cart, 'cart', 0x836346, 0, 0.99, -0.81, 1.12, 0.5, 0.1);
  form(cart, 'cart', 0x8a362c, 0, 0.9, -0.22, 0.99, 0.18, 0.53);
  // The curved white hood is open toward the horse. Strips meet at each rib.
  const cover = (angle: number) =>
    [2.086 + 0.387 * Math.cos(angle), -0.534 + 0.62 * Math.sin(angle)] as const;
  for (let i = 0; i < 10; i++) {
    const [y, z] = cover(i * 0.207 - 1.28),
      [u, v] = cover((i + 1) * 0.207 - 1.28);
    const roof = form(
      cart,
      'cart',
      i % 3 === 0 ? 0xe2d2ab : 0xf4ead2,
      0,
      (u + y) * 0.5,
      (v + z) * 0.5,
      1.184,
      0.047,
      Math.hypot(u - y, v - z) + 0.007,
    );
    roof.rotation.x = -Math.atan2(u - y, v - z);
    for (const s of [-1, 1]) {
      rod(cart, 0xcc9d51, [s * 0.582, y, z], [s * 0.582, u, v], 0.023);
      if (i % 2 === 0) rod(cart, 0x745132, [s * 0.534, 0.944, -0.735], [s * 0.534, y, z], 0.014);
    }
  }
  for (const s of [-1, 1]) {
    form(cart, 'cart', 0x1b594f, s * 0.511, 0.823, -0.36, 0.083, 0.282, 1.217);
    form(cart, 'cart', 0xc03425, s * 0.552, 0.863, -0.36, 0.022, 0.102, 1.178);
    rod(cart, 0xc79043, [s * 0.532, 1.026, -1.023], [s * 0.532, 1.026, 0.241], 0.026);
    rod(cart, 0x413122, [s * 0.561, tyre, axleZ], [s * 0.741, tyre, axleZ], 0.073);
    form(cart, 'hide', 0xd1a93e, s * 0.744, tyre, axleZ, 0.044, 0.059, 0.059);
    const [u, v] = cover(0.79);
    rod(cart, 0x8d602d, [s * 0.554, 0.865, 0.204], [s * 0.554, u, v], 0.022);
    form(cart, 'hide', 0xb8342d, s * 0.554, u - 0.091, v, 0.032, 0.106, 0.037);
  }
  contact(cart, 0, axleZ, 2.38, 2.86);
  contact(cart, 0, 1.92, 1.466, 2.96);
  const wheels: Object3D[] = [];
  for (const side of [-1, 1]) {
    rod(cart, 0x64452e, [side * 0.48, 0.57, -0.7], [side * 0.38, 1.02, 1.9], 0.04);
    const wheel = node(cart, side * 0.63, tyre, axleZ);
    contact(cart, side * 0.63, axleZ, 0.43, 0.83);
    wheels.push(wheel);
    form(wheel, 'rim', 0x3e3730, 0, 0, 0, 0.49, 0.49, 0.49).rotation.y = Math.PI / 2;
    for (let j = 0; j < 8; j++) {
      const a = (j * Math.PI) / 8,
        dy = 0.47 * Math.sin(a),
        dz = 0.47 * Math.cos(a);
      rod(wheel, 0xa28256, [0, -dy, -dz], [0, dy, dz], 0.016);
    }
    rod(cart, 0x775837, [side * 0.54, 0.86, -1.04], [side * 0.54, 0.86, 0.29], 0.045);
    rod(cart, 0x4b382a, [side * 0.17, 1.65, 0.23], [side * 0.12, 1.95, 2.68], 0.014);
  }
  const driver = node(cart, 0, 0, -0.22);
  rider(driver, 1.15, 0x4d616e);
  const material = new MeshLambertMaterial();
  const batches = (Object.keys(shapes) as Shape[]).map((shape) => {
    const items = parts.filter((p) => p.shape === shape);
    const batch = new InstancedMesh(shapes[shape], material, items.length);
    batch.frustumCulled = false;
    const colour = new Color();
    items.forEach((p, i) => batch.setColorAt(i, colour.setHex(p.colour)));
    group.add(batch);
    return { batch, items };
  });
  const landmarks = plateauStops(course, group);
  const contactBatch = new InstancedMesh(
    new PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    landmarks.contactMaterial,
    contactNodes.length,
  );
  contactBatch.frustumCulled = false;
  group.add(contactBatch);
  const pose = course.place(6841, 15.7);
  const state = { camelHead: 0, cartPosition: 0, turnRadians: 0, innerRoll: 0, outerRoll: 0 };
  function update(time: number, metres: number) {
    landmarks.update(time, metres);
    const nearAnimals =
      Math.abs(metres - 128) < 150 ||
      Math.abs(metres - 1541) < 150 ||
      Math.abs(metres - 6850) < 190;
    for (const { batch } of batches) batch.visible = nearAnimals;
    contactBatch.visible = nearAnimals;
    if (!nearAnimals) return;
    camels.forEach((neck, i) => {
      neck.rotation.x = 0.065 * Math.sin(time * 1.35 + i * 1.84);
      neck.rotation.y = 0.16 * Math.sin(time * 0.63 + i);
    });
    // The axle is tangent to the paired ruts. Turning about one common centre
    // makes each tyre cover its own distance, including through a full loop.
    const turn = speed * time,
      yaw = pose.heading + 0.21 + turn - 30 * speed;
    const c = Math.cos(yaw),
      s = Math.sin(yaw);
    cart.position.set(
      pose.x - radius * c - axleZ * s,
      pose.y - 0.25,
      pose.z + radius * s - axleZ * c,
    );
    cart.rotation.y = yaw;
    walk(time);
    for (const wheel of wheels) wheel.rotation.x = (turn * (radius - wheel.position.x)) / tyre;
    state.turnRadians = turn;
    state.innerRoll = wheels[1]!.rotation.x;
    state.outerRoll = wheels[0]!.rotation.x;
    actors.updateMatrixWorld(true);
    contactNodes.forEach((pad, i) => contactBatch.setMatrixAt(i, pad.matrixWorld));
    contactBatch.instanceMatrix.needsUpdate = true;
    for (const { batch, items } of batches) {
      items.forEach((p, i) => batch.setMatrixAt(i, p.node.matrixWorld));
      batch.instanceMatrix.needsUpdate = true;
    }
    state.camelHead = camels[2]!.rotation.x;
    state.cartPosition = cart.position.x;
  }
  update(0, 0);
  return {
    group,
    landmarks,
    state,
    update,
    dispose() {
      contactBatch.geometry.dispose();
      contactBatch.dispose();
      landmarks.dispose();
      group.removeFromParent();
      for (const { batch } of batches) batch.dispose();
      for (const geometry of Object.values(shapes)) geometry.dispose();
      material.dispose();
      actors.clear();
      group.clear();
    },
  };
}
