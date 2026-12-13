type LandmarkFraming = 'forward' | 'alongside' | 'right' | 'left';

interface Point {
  x: number;
  y: number;
  z: number;
}

/** Turn on an arc around the bike. Mixing two camera positions directly can
 * pass through the rider as the landmark falls behind on a bend. */
export function roadView(
  camera: Point,
  ahead: Point,
  rider: Point,
  targetX: number,
  targetZ: number,
  blend: number,
  lift: number,
  pitch: number,
  distance: number,
  view: LandmarkFraming | 'panorama' = 'forward',
) {
  const dx = rider.x - camera.x;
  const dz = rider.z - camera.z;
  const tx = targetX - rider.x;
  const tz = targetZ - rider.z;
  const radius = Math.hypot(dx, dz);
  const length = Math.hypot(tx, tz);
  if (!length || !radius) return;
  // Ease out over the last part of the approach instead of looking backwards.
  const dot = (dx * tx + dz * tz) / (radius * length);
  // The caldera spans the side of the road, including the dusk view over the shoulder.
  // Close subjects pass beside the rider before the camera returns to the road.
  // Fade the turn before the bearing can wrap behind the camera.
  const visibility = view !== 'forward' ? (dot + 0.94) / 0.37 : (dot + 0.2) / 0.6;
  const forward = view === 'panorama' ? 1 : Math.min(1, Math.max(0, visibility));
  const weight = blend * forward * forward * (3 - 2 * forward);
  if (!weight) return;
  // Keep small subjects beside the jersey. A nearby subject needs
  // a larger turn around the rider for the same angle at the camera.
  const bearing = Math.atan2(dx * tz - dz * tx, dx * tx + dz * tz);
  const side = view === 'right' ? 1 : view === 'left' ? -1 : 0;
  const offset = side * 0.245 * (1 + Math.min(1, distance / length));
  const angle = (bearing - offset) * weight;
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  const ux = (dx * cos - dz * sin) / radius;
  const uz = (dz * cos + dx * sin) / radius;
  const follow = radius + (distance - radius) * weight;
  camera.x = rider.x - follow * ux;
  camera.z = rider.z - follow * uz;
  camera.y += (rider.y + 1.8 + lift - camera.y) * weight;
  // Preserve the bend ahead as the view returns to the road.
  ahead.x += (ux - dx / radius) * 14 + (rider.x + (14 * dx) / radius - ahead.x) * weight;
  ahead.z += (uz - dz / radius) * 14 + (rider.z + (14 * dz) / radius - ahead.z) * weight;
  ahead.y += (rider.y + pitch - ahead.y) * weight;
}

/** Preserve the grade to the landmark, expressed at the 14 m chase sightline.
 * Allow room below the wheel both when the eye rises and when it tilts up. */
export function landmarkView(
  camera: Point,
  ahead: Point,
  rider: Point,
  target: Point,
  blend: number,
  rise: number,
  lift = 0.37,
  followGrade = true,
  view: LandmarkFraming = 'forward',
) {
  const span = Math.hypot(target.x - rider.x, target.z - rider.z);
  if (!span) return;
  const grade = followGrade ? (target.y - rider.y) / span : 0;
  const pitch = rise + 14 * grade;
  const distance = 4.85 + 1.2 * lift + 0.75 * Math.max(0, pitch);
  roadView(camera, ahead, rider, target.x, target.z, blend, lift, pitch, distance, view);
}

/** Preserve the authored sightline from the eye to a point above the landmark.
 * The camera can then move back along the same bearing to leave room for the bike. */
export function aimAtLandmark(
  camera: Point,
  ahead: Point,
  rider: Point,
  target: Point,
  blend: number,
  targetHeight: number,
  eyeHeight: number,
  back: number,
  sightline: number,
  view: LandmarkFraming = 'forward',
) {
  const span = Math.max(1, Math.hypot(target.x - rider.x, target.z - rider.z));
  const slope = (target.y + targetHeight - rider.y - eyeHeight) / (span + back);
  // Limit the rise to half the 14 m look-ahead to keep the tyre above the HUD.
  const pitch = Math.min(7, eyeHeight + sightline * slope);
  landmarkView(camera, ahead, rider, target, blend, pitch, eyeHeight - 1.8, false, view);
}
