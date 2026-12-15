import { StreetFlag } from './broadway-fleet';
import { roadView } from './road-view';
import {
  DoubleSide,
  MeshBasicMaterial,
  MeshStandardMaterial,
  SRGBColorSpace,
  TextureLoader,
  Group,
  type Texture,
  type InstancedMesh,
  type Vector3,
} from 'three/webgpu';
import type { Course, CoursePlace } from './course';
import { BroadwayBus } from './broadway-bus';
import { KnicksStreet } from './world-knicks';

const place = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const courtyard = (station: number) =>
  Math.abs(station - 98) < 61 || Math.abs(station - 2720) < 75 || Math.abs(station - 5340) < 85;

// Each approach eases onto a constant bearing and back. A moving vehicle
// can pass the camera without pulling the view around behind the rider.
const BROADWAY_VIEWS = [
  { station: 80, before: 48, after: 23, lateral: -7.4, lift: 0.5, rise: 1.8, distance: 5.56 },
  { station: 1420, before: 39, after: 31, lateral: 2.2, lift: 0.24, rise: 1.67, distance: 5.4 },
  { station: 2650, before: 64, after: 52, lateral: -4.7, lift: 0.1, rise: 3.8, distance: 6.76 },
  { station: 3880, before: 54, after: 32, lateral: -2.85, lift: 0.28, rise: 1.97, distance: 5.43 },
  { station: 5270, before: 66, after: 50, lateral: 4.96, lift: 0.29, rise: 3.64, distance: 6.65 },
  { station: 6690, before: 108, after: 70, lateral: 0, lift: 0.39, rise: 4.18, distance: 7.37 },
];

export class BroadwayRace {
  readonly root = new Group();
  private readonly cityFlag = new StreetFlag();
  readonly bus = new BroadwayBus();
  private readonly fans = new MeshBasicMaterial({
    side: DoubleSide,
    alphaTest: 0.47,
    color: 0xe6d9cc,
  });
  private readonly churches = new MeshBasicMaterial({ side: DoubleSide, color: 0xe7dacc });
  private readonly bronze = new MeshStandardMaterial({
    vertexColors: true,
    metalness: 0.38,
    roughness: 0.35,
    emissive: 0x282018,
  });
  readonly materials = {
    BroadwayFans: this.fans,
    BroadwayChurches: this.churches,
    ChargingBull: this.bronze,
  };
  private readonly drawn = {
    paradeFloatStation: null as number | null,
    tickerHeight: null as number | null,
    paradeBusStation: null as number | null,
    paradeTime: 0,
    floatWheelAngle: null as number | null,
    bowlingGreenFlag: null as number | null,
  };
  static async load(course: Course) {
    const race = new BroadwayRace(course);
    try {
      for (const [material, key] of [
        [race.fans, 'fans'],
        [race.churches, 'churches'],
      ] as const) {
        const map = await new TextureLoader().loadAsync('courses/knicks-' + key + '.webp');
        map.flipY = false;
        map.colorSpace = SRGBColorSpace;
        material.map = map;
        race.owned.add(map);
      }
      return race;
    } catch (error) {
      race.dispose();
      throw error;
    }
  }
  private readonly owned = new Set<{ dispose(): void }>();
  private readonly resources: { dispose(): void }[] = [];
  private readonly street = new KnicksStreet(<T extends Texture>(texture: T) => {
    this.owned.add(texture);
    return texture;
  }, this.resources);
  private readonly points = Array.from({ length: 75 }, (_, i) => ({
    metres: (i - 6) * 5,
    height: 0,
  }));
  private readonly origin = place();
  private readonly sample = place();
  private metres = 0;
  private readonly heightAt = (ahead: number) =>
    this.course.place(this.metres + ahead, 0, this.sample).y - this.origin.y;
  private constructor(private readonly course: Course) {
    this.street.build(course.file.roadHalfWidth, this.points.length);
    this.root.add(this.street.group, this.bus.root, this.cityFlag.mesh);
    this.street.group.traverse((object) => {
      const mesh = object as InstancedMesh;
      if (mesh.isInstancedMesh) this.owned.add(mesh);
    });
    for (const item of this.resources) this.owned.add(item);
  }
  update(metres: number, time: number) {
    this.metres = metres;
    const origin = this.course.place(metres, 0, this.origin);
    this.root.position.set(origin.x, origin.y, origin.z);
    this.root.rotation.y = origin.heading;
    for (const p of this.points) p.height = this.heightAt(p.metres);
    const flag = this.cityFlag.mesh;
    flag.visible = metres < 133;
    this.drawn.bowlingGreenFlag = null;
    if (flag.visible) {
      flag.position.set(-12.5, this.heightAt(98.4 - metres) + 5.75, metres - 98.4);
      this.drawn.bowlingGreenFlag = this.cityFlag.wave(time);
    }
    this.street.lay(this.points, metres);
    this.street.setTime(time);
    this.street.place(metres, this.heightAt, 7150 - metres, courtyard);
    // The bus rolls continuously within its Broadway block, then comes to rest outside the view.
    const station = 3923 + 9 * Math.sin(time * 0.066);
    this.bus.root.visible = Math.abs(station - metres) < 180;
    if (this.bus.root.visible)
      this.bus.root.position.set(-4.4, this.heightAt(station - metres), metres - station);
    this.drawn.paradeBusStation = this.bus.root.visible ? metres - this.bus.root.position.z : null;
    this.drawn.paradeTime = time;
  }
  report() {
    this.street.paradePose(this.metres, this.drawn);
    return this.drawn;
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    const at = this.course.place(metres, 0, this.origin);
    for (const view of BROADWAY_VIEWS) {
      const delta = metres - view.station;
      const t = 1 - Math.abs(delta) / (delta < 0 ? view.before : view.after);
      if (t <= 0) continue;
      const share = t * t * (3 - 2 * t);
      const target = this.course.place(metres + 14, view.lateral, this.sample);
      const grade = Math.tan(at.pitch);
      roadView(
        camera,
        ahead,
        at,
        target.x,
        target.z,
        share,
        view.lift - view.distance * grade,
        view.rise + 14 * grade,
        view.distance,
      );
      break;
    }
  }
  dispose() {
    this.cityFlag.dispose();
    for (const item of this.owned) item.dispose();
    this.owned.clear();
    this.bus.dispose();
    this.fans.dispose();
    this.churches.dispose();
    this.bronze.dispose();
  }
}
