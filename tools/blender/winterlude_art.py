"""Bake the original Winterlude sculpture and canal-side hotel into the map."""
import math
from pathlib import Path

from iten_landmarks import site
from worldkit import Painted

ASSETS = Path(__file__).with_name("assets")


def meshes(name):
    # Only read the meshes. Leave the source files' studio lights and cameras out of the race.
    import bpy
    with bpy.data.libraries.load(str(ASSETS / f"winterlude-{name}.blend")) as (source, target):
        target.objects = [obj for obj in source.objects if obj.startswith(("Château • ", "Sirocco • "))]
    for obj in target.objects:
        yield obj.data
        bpy.data.objects.remove(obj)


def stamp(mesh, paint, at, scale, yaw, height):
    """Both models use metres, +Z up and a front face looking down −Y."""
    c, s = scale * math.cos(yaw), scale * math.sin(yaw)
    points = [at(c*x - s*y, s*x + c*y, scale*z + height) for x, y, z in (v.co for v in mesh.vertices)]
    colour = tuple(mesh.materials[0].diffuse_color)
    # Thin trim shares edges after the exporter's millimetre weld.
    seen = set()
    for face in mesh.polygons:
        vertices = [points[i] for i in face.vertices]
        corners = frozenset(tuple(round(x, 3) for x in v) for v in vertices)
        if len(corners) != len(vertices) or corners in seen:
            continue
        seen.add(corners)
        paint.face(vertices, [colour] * len(vertices))


def landmarks(k):
    stone = Painted(k)
    glow = Painted(k, "glow-window")
    # The path curves left here. Angle the front of the hotel across the bend on the right bank.
    hotel, _ = site(k, 166, -53)
    for mesh in meshes("chateau"):
        finish = mesh.materials[0].name.split(" • ")[-1]
        paint = glow if finish in ("Room lights", "Warm windows", "Ballroom") else stone
        stamp(mesh, paint, hotel, 1, -2.25, 3.15)

    # Only the faceted ice needs the animated shader. Stone plinth and lit trim share
    # the canal's existing draws. The return lane runs the other way, 20 m to the left.
    k.B["RideauDragon"] = type(stone.b)("RideauDragon", "terrain")
    ice = Painted(k, "RideauDragon")
    start, _ = site(k, 10, -6.65)
    gallery, _ = site(k, 4152, 26.65)
    for mesh in meshes("dragon"):
        paint = {"Aurora": glow, "Basalt": stone}.get(mesh.materials[0].name, ice)
        stamp(mesh, paint, start, 1.16, -math.pi / 2, .041)
        stamp(mesh, paint, gallery, 1.16, math.pi / 2, .041)
