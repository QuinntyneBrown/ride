// Sample the actual baked terrain. No ray tests or course-wide search in a ride frame.
// node tools/blender/build_landscape.mjs <output folder> <course id> ...
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { GLTFLoader } from "../../frontend/node_modules/three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "../../frontend/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js";
import { Vector3 } from "../../frontend/node_modules/three/build/three.module.js";

const trees = new Set(
  "fir aspen palm cypress cherry acacia oak maple willow olive eucalyptus birch jungle redwood jacaranda".split(
    " ",
  ),
);
const fixtures = new Set(
  "lantern boulevard neon harbour bench raceflags festival paris pagoda boardwalk chevron planter cafe resort neoclassic".split(
    " ",
  ),
);

const round = (v) => Math.round(v * 100) / 100;
const cell = (x, z) => Math.floor(x / 6) * 100000 + Math.floor(z / 6);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

// Scatter on alternate sides with a minimum gap. A turn on a closed circuit
// has the same positions every lap. Thin repeated stretches in the placement grid.
function plan(file, profile) {
  let seed = [...file.id].reduce((a, c) => 31 * a + c.charCodeAt(0), 17) >>> 0;
  const random = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const lap = profile.lap;
  const indoor = lap && lap <= 250;
  const queries = new Map();
  const occupied = new Map();
  const points = file.points,
    width = file.roadHalfWidth;
  function point(at, lane) {
    const i = at / file.step + file.startIndex,
      a = Math.floor(i) * 3,
      t = i - Math.floor(i);
    const interpolate = (k) => points[a + k] * (1 - t) + points[a + k + 3] * t;
    const dx = interpolate(3) - interpolate(-3),
      dz = interpolate(5) - interpolate(-1);
    const factor = lane / (Math.hypot(dx, dz) || 1);
    return {
      x: interpolate(0) - dz * factor,
      y: interpolate(1),
      z: interpolate(2) + dx * factor,
    };
  }
  const layers = profile.models.map((model, order) => {
    const tree = trees.has(model),
      fixture = fixtures.has(model);
    const spacing = indoor
      ? 31
      : tree
        ? 22
        : fixture
          ? model === "harbour"
            ? 14
            : 29
          : 10;
    const clear = tree
      ? 2.7
      : ["resort", "cafe"].includes(model)
        ? 1.95
        : fixture
          ? 0.98
          : 1.17;
    const pending = [];
    let n = order;
    for (
      let d = 3 + order * 5.8;
      d < (lap || file.lengthMetres) - 1;
      d += spacing * (fixture ? 1 : 0.66 + random() * 0.71)
    ) {
      const side =
        indoor || profile.side === "left"
          ? -1
          : profile.side === "right"
            ? 1
            : ++n % 2
              ? 1
              : -1;
      if (
        d > (profile.until?.[model] ?? Infinity) ||
        profile.skip?.some(([a, b]) => a <= d && d <= b)
      )
        continue;
      const wide = profile.wide?.find(([a, b]) => a <= d && d <= b);
      const index = side < 0 ? 0 : 1;
      const curb = Math.max(
        width,
        wide?.[2 + index] ?? profile.widths?.[index] ?? 0,
      );
      const offset = indoor
        ? Math.max(width + 1.1, 6.2)
        : curb + clear + (fixture ? 0.09 : random() * 0.78);
      const lane = round(side * offset);
      const at = round(d);
      const pos = point(at, lane);
      const h = cell(pos.x, pos.z);
      let conflict = false;
      for (let i = -1; i < 2; i++)
        for (let j = -1; j < 2; j++) {
          for (const other of occupied.get(h + 100000 * i + j) ?? []) {
            if (
              Math.abs(pos.y - other.y) < 2 &&
              Math.hypot(pos.x - other.x, pos.z - other.z) < (tree ? 3.5 : 2.25)
            )
              conflict = true;
          }
        }
      if (conflict) continue;
      if (!occupied.has(h)) occupied.set(h, []);
      occupied.get(h).push(pos);
      const query = { ...pos, at, lane, top: -Infinity, blocked: false };
      if (!queries.has(h)) queries.set(h, []);
      queries.get(h).push(query);
      pending.push(query);
    }
    return { model, tree, fixture, pending };
  });
  return { queries, layers, lap };
}

// Barycentric vertical intersection. Ignore the underside of the world,
// short vertical faces, water and hanging objects above the planting bed.
function ground(queries, scene, lap) {
  scene.updateMatrixWorld();
  scene.traverse((mesh) => {
    if (
      !mesh.isMesh ||
      /^(Sea_|Sky_|Sun|Moon|Glow|Peaks|Halos|Confetti|Smoke|Leaves|Foliage|Windows|Start|.*Water|.*Waves|.*Ocean|.*Crowd|.*Fans|.*Trees|.*Surf_)/.test(
        mesh.name,
      )
    )
      return;
    const { index, attributes } = mesh.geometry;
    const vertices = attributes.position;
    const v = new Vector3(),
      xyz = new Float64Array(vertices.count * 3);
    for (let i = 0; i < vertices.count; i++)
      v.fromBufferAttribute(vertices, i)
        .applyMatrix4(mesh.matrixWorld)
        .toArray(xyz, i * 3);
    const count = index?.count ?? vertices.count;
    const address = (i) => 3 * (index ? index.getX(i) : i);
    for (let i = 0; i < count; i += 3) {
      const a = address(i),
        b = address(i + 1),
        c = address(i + 2);
      const x = xyz[a],
        y = xyz[a + 1],
        z = xyz[a + 2];
      const u = xyz[b] - x,
        v = xyz[b + 2] - z,
        r = xyz[c] - x,
        s = xyz[c + 2] - z;
      const det = u * s - v * r;
      if (Math.abs(det) < 0.002) continue;
      const left = Math.floor((x + Math.min(0, u, r)) / 6),
        right = Math.floor((x + Math.max(0, u, r)) / 6);
      const front = Math.floor((z + Math.min(0, v, s)) / 6),
        back = Math.floor((z + Math.max(0, v, s)) / 6);
      if ((right - left + 1) * (back - front + 1) > 18000) continue;
      for (let j = left; j <= right; j++)
        for (let k = front; k <= back; k++) {
          const hits = queries.get(j * 100000 + k);
          if (!hits) continue;
          for (const q of hits) {
            const m = ((q.x - x) * s - (q.z - z) * r) / det,
              n = ((q.z - z) * u - (q.x - x) * v) / det;
            if (m < 0 || n < 0 || m + n > 1) continue;
            const dy = y + (xyz[b + 1] - y) * m + (xyz[c + 1] - y) * n - q.y;
            if (dy > 1.1 && dy < 3.3) q.blocked = true;
            else if (dy <= 1.1 && dy >= (lap ? -3.5 : -1.4))
              q.top = Math.max(q.top, dy);
          }
        }
    }
  });
}

async function build(dir, id) {
  const profile = JSON.parse(
    readFileSync(new URL("./landscapes/" + id + ".json", import.meta.url)),
  );
  const out = join(dir, id + ".course.json");
  const original = readFileSync(out, "utf8")
    .trimEnd()
    .replace(/,"landscape":\[.*$/, "}");
  const file = JSON.parse(original);
  const buffer = readFileSync(join(dir, id + ".glb"));
  const { scene } = await loader.parseAsync(
    buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.length),
    "",
  );
  const { queries, layers, lap } = plan(file, profile);
  ground(queries, scene, lap <= 250);
  const landscape = layers.map(({ model, pending, tree, fixture }) => {
    const sites = [];
    for (const q of pending) {
      if (
        !Number.isFinite(q.top) ||
        q.blocked ||
        (!(lap <= 250) && fixture && q.top > 0.45)
      )
        continue;
      sites.push(q.at, q.lane, round(q.top));
    }
    return { model, kind: tree ? "tree" : fixture ? "fixture" : "bed", sites };
  });
  console.log(id, ...landscape.map((g) => g.model + "=" + g.sites.length / 3));
  if (landscape.some((g) => !g.sites.length)) throw Error("No clear ground");
  const suffix = JSON.stringify({
    landscape,
    atmosphere: profile.light,
    ...(lap ? { scenicLap: lap } : {}),
  });
  writeFileSync(out, original.slice(0, -1) + "," + suffix.slice(1) + "\n");
}
const [dir, ...ids] = process.argv.slice(2);
for (const id of ids)
  try {
    await build(dir, id);
  } catch (e) {
    console.error(id, e);
    process.exitCode = 1;
  }
