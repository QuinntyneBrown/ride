/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { Color, Mesh, MeshStandardMaterial, Vector3 } from 'three/webgpu';
import { afterEach, expect, it, vi } from 'vitest';
import { CourseCyclistKit } from './course-cyclist';
import { RiderBody } from './rider-body';

afterEach(() => vi.unstubAllGlobals());

it('pedals forward with the baked rider seated and out of the saddle', async () => {
  // Skip optional fabric images while loading the same skeleton and clips as the race.
  vi.stubGlobal('Image', undefined);
  const glb = readFileSync('projects/ride/public/riders/rider.glb', 'base64');
  const body = await RiderBody.load('data:model/gltf-binary;base64,' + glb);
  const frame = new MeshStandardMaterial();
  const kit = new CourseCyclistKit(frame, body);
  const rider = kit.make(new Color(0xe34922), 4);
  const rig = rider.still.parent!;
  const ankle = rig.getObjectByName('footR')!;
  const geometry = kit.shapes().pedal;
  const pedal = rig.children.find(
    (part) => part instanceof Mesh && part.geometry === geometry && part.matrix.elements[12] > 0,
  )!;
  try {
    for (const standing of [0, 1]) {
      // The right pedal starts at the top. During the downstroke it must pass in front (−Z).
      for (let step = 0; step <= 32; step++) {
        const turn = (step * Math.PI) / 16;
        rider.pose(turn, standing);
        const pedalPosition = new Vector3().setFromMatrixPosition(pedal.matrix);
        expect(pedalPosition.z).toBeCloseTo(0.09 - 0.1725 * Math.sin(turn), 5);
        expect(pedalPosition.y).toBeCloseTo(0.28 + 0.1725 * Math.cos(turn), 5);

        // Compare the baked ankle to the pedal plus the offset up and back through the shoe.
        const pitch = -0.22 + 0.2 * Math.cos(turn + 0.5);
        const target = new Vector3(-0.005, 0.085, 0.115)
          .applyAxisAngle(new Vector3(1, 0, 0), pitch)
          .add(pedalPosition);
        const actual = rig.worldToLocal(ankle.getWorldPosition(new Vector3()));
        expect(actual.distanceTo(target)).toBeLessThan(0.004);
      }
    }
  } finally {
    rider.owned.forEach((part) => part.dispose());
    kit.dispose();
    body.dispose();
    frame.dispose();
  }
});
