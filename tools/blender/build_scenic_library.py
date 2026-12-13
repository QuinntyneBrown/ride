"""Run blender -b --factory-startup --python tools/blender/build_scenic_library.py.

Each model has an origin at grade. The .blend lays them out for review. The GLB
keeps every model at the origin, ready to instance in right-handed, Y-up space.
"""
import random
import subprocess
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenic_botany
import scenic_ground
import scenic_streets


def linear(value):
    def channel(x):
        return x / 12.92 if x <= .04045 else ((x+.055) / 1.055)**2.4
    return [channel(((value >> shift) & 255) / 255) for shift in (16, 8, 0)] + [1]


class Painter:
    def __init__(self, name):
        self.rng = random.Random(name)
        self.points, self.faces, self.colours = [], [], []
        self.vertices = {}

    def face(self, points, colours):
        assert len(points) == len(colours) >= 3
        indices = []
        for point, tint in zip(points, colours):
            key = (*point, tint)
            if key not in self.vertices:
                self.vertices[key] = len(self.points)
                self.points.append(point)
                self.colours.append(tint)
            indices.append(self.vertices[key])
        self.faces.append(indices)

    def band(self, lower, upper, colour):
        for j in range(len(lower)):
            self.face([lower[j-1], lower[j], upper[j], upper[j-1]], [colour]*4)

    def box(self, centre, size, colour, yaw=0):
        x, y, z = centre
        w, d, h = size
        a, b = cos(yaw), sin(yaw)
        base = [(x+i*w*a/2-j*d*b/2, y+i*w*b/2+j*d*a/2,z)
                for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        top = [(u,v,z+h) for u,v,_ in base]
        self.band(base, top, colour)
        self.face(base[::-1], [colour]*4)
        self.face(top, [colour]*4)

    def beam(self, start, end, radius, colour, sides=6):
        axis = (Vector(end)-Vector(start)).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        offsets = [radius*(u*cos(i*tau/sides)+v*sin(i*tau/sides)) for i in range(sides)]
        self.band([Vector(start)+p for p in offsets], [Vector(end)+p for p in offsets], colour)

    def ellipsoid(self, centre, radii, colour, sides=8, rings=4):
        x, y, z = centre
        w, d, h = radii
        for j in range(1,rings):
            t = tau*(j/rings-.5)/2
            ring = [(x+w*cos(t)*cos(i*tau/sides), y+d*cos(t)*sin(i*tau/sides), z+h*sin(t))
                    for i in range(sides)]
            if j > 1:
                self.band(last, ring, colour)
            for i in range(sides):
                if j == 1:
                    self.face([(x,y,z-h),ring[i],ring[i-1]], [colour]*3)
                if j == rings-1:
                    self.face([(x,y,z+h),ring[i-1],ring[i]], [colour]*3)
            last = ring


class Library:
    def __init__(self):
        self.models = []

    def model(self, name, draw):
        p = Painter(name)
        draw(p)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(p.points, [], p.faces)
        assert mesh.polygons and not mesh.validate(), name
        paint = mesh.color_attributes.new(name='Colour', type='BYTE_COLOR', domain='POINT')
        paint.data.foreach_set('color', [c for value in p.colours for c in linear(value)])
        mesh.color_attributes.active_color = paint
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        self.models.append(obj)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = Library()
    for collection in (scenic_botany, scenic_ground, scenic_streets):
        collection.build(kit)
    dest = HERE.parents[1] / 'frontend/projects/ride/public/worlds/scenic-library.glb'
    bpy.ops.export_scene.gltf(filepath=str(dest), export_format='GLB', export_normals=False,
                              export_texcoords=False, export_vertex_color='ACTIVE',
                              export_materials='NONE', export_animations=False)
    subprocess.run(['node', str(HERE / 'meshopt_glb.mjs'), str(dest)], check=True)
    for i, obj in enumerate(kit.models):
        obj.location = ((i%10)*6, (i//10)*6, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'scenes/scenic-library.blend'), compress=True)


if __name__ == '__main__':
    main()
