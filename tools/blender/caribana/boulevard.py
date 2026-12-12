"""Build one 24 m Caribana section. Run blender -b -t 1 --factory-startup -P tools/blender/caribana/boulevard.py"""
from pathlib import Path

import bpy

output = Path(__file__).resolve().parents[3] / "frontend/projects/ride/public/worlds/caribana/boulevard.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
vertices, faces, colours = [], [], []


def panel(colour, points):
    first = len(vertices)
    vertices.extend(points)
    faces.append(tuple(range(first, len(vertices))))
    colours.extend([(*colour, 1)] * len(points))


# The traffic lanes flank a clear centre. Break the paint at the same cadence across seams.
for side in [-1, 1]:
    x = side * 1.86
    for start in range(1, 24, 8):
        panel((0.78, 0.76, 0.65), [(x + dx, start + dy, 0.041)
                                  for dx, dy in [(-0.06, 0), (0.06, 0), (0.06, 2.7), (-0.06, 2.7)]])

# Banners just inside the barricades. Alternating feather fans echo the band colours.
gold = (1, 0.57, 0.025)
coral = (0.94, 0.055, 0.12)
aqua = (0.005, 0.62, 0.67)
for side in [-1, 1]:
    for i, centre in enumerate([3, 15]):
        def cloth(colour, points, inset=0):
            panel(colour, [(side * (6.87 - inset), centre + side * u, z) for u, z in points])

        cloth((0.008, 0.052, 0.12), [(-2, 0.19), (2, 0.19), (2, 1), (-2, 1)])
        for sign in [-1, 1]:
            for j, colour in enumerate([aqua, gold, coral][::side if i else -side]):
                u = sign * (0.46 + 0.62 * j)
                cloth(colour, [(u - sign * 0.45, 0.21), (u, 0.45),
                               (u + sign * 0.26, 0.98), (u - sign * 0.18, 0.77)], 0.012)
        cloth(gold, [(-0.16, 0.66), (0, 0.39), (0.16, 0.66), (0, 0.94)], 0.015)

mesh = bpy.data.meshes.new("Boulevard")
mesh.from_pydata(vertices, [], faces)
pigment = mesh.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="POINT")
for vertex, colour in zip(pigment.data, colours):
    vertex.color = colour
bpy.context.collection.objects.link(bpy.data.objects.new("Lane paint and rail banners", mesh))
bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_vertex_color="ACTIVE",
                          export_materials="NONE", export_normals=True)
