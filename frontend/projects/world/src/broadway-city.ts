import { BoxGeometry, Group, Mesh, MeshBasicMaterial, PlaneGeometry } from 'three/webgpu';
import { canvasTexture } from './world-kit';

export class StreetBlade {
  readonly mesh: Mesh;
  private readonly plane = new PlaneGeometry(3.06, 0.69);
  private readonly material: MeshBasicMaterial;
  constructor(text: string) {
    const map = canvasTexture(512, 112, (g) => {
      g.fillStyle = '#191e25';
      g.fillRect(0, 0, 512, 112);
      g.strokeStyle = '#eee5d8';
      g.lineWidth = 4;
      g.strokeRect(5, 5, 502, 102);
      g.fillStyle = '#f2ece2';
      g.font = 'bold 72px sans-serif';
      g.textAlign = 'center';
      g.fillText(text, 256, 80, 469);
    });
    this.material = new MeshBasicMaterial({ map });
    this.mesh = new Mesh(this.plane, this.material);
  }
  dispose() {
    this.material.map?.dispose();
    this.material.dispose();
    this.plane.dispose();
  }
}

export class ChurchClock {
  readonly root = new Group();
  private readonly dial = new PlaneGeometry(4.72, 4.72);
  private readonly pigment = new MeshBasicMaterial({
    map: canvasTexture(384, 384, (g) => {
      g.translate(192, 192);
      g.fillStyle = '#684839';
      g.rotate(Math.PI / 4);
      g.fillRect(-134, -134, 268, 268);
      g.rotate(-Math.PI / 4);
      g.strokeStyle = '#eac785';
      g.lineWidth = 8;
      g.beginPath();
      g.arc(0, 0, 136, 0, Math.PI * 2);
      g.fillStyle = '#172328';
      g.fill();
      g.stroke();
      g.fillStyle = '#ffda84';
      for (let i = 0; i < 60; i++) {
        if (i % 5) g.fillRect(-1.5, -128, 3, 5);
        else g.fillRect(-4.5, -128, 9, 23);
        g.rotate(Math.PI / 30);
      }
    }),
    alphaTest: 0.6,
  });
  private readonly gold = new MeshBasicMaterial({ color: 0xffcf63 });
  private readonly longHand = new BoxGeometry(0.086, 1.61, 0.064);
  private readonly shortHand = new BoxGeometry(0.129, 1.18, 0.083);
  private readonly minute = new Mesh(this.longHand, this.gold);
  private readonly hour = new Mesh(this.shortHand, this.gold);
  constructor() {
    this.longHand.translate(0, 0.568, 0.076);
    this.shortHand.translate(0, 0.41, 0.15);
    this.root.add(new Mesh(this.dial, this.pigment), this.minute, this.hour);
    this.root.rotation.y = Math.PI / 2 - 0.88;
  }
  move(time: number) {
    // Ten past ten on the morning of the parade. The hands follow elapsed class time.
    this.minute.rotation.z = -Math.PI * 2 * (1 / 6 + time / 3600);
    this.hour.rotation.z = -Math.PI * 2 * ((10 + 1 / 6) / 12 + time / 43200);
    return this.minute.rotation.z;
  }
  dispose() {
    this.longHand.dispose();
    this.shortHand.dispose();
    this.dial.dispose();
    this.gold.dispose();
    this.pigment.map?.dispose();
    this.pigment.dispose();
  }
}
