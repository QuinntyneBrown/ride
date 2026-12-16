"""Trail furniture on Park Boulevard. Local X follows the road, local Y points left."""

import math

import bpy
from worldkit import lin


class Site:
    def __init__(self, k, art, d, left, turn=0, follow_grade=False):
        self.art = art
        self.x, self.y, self.z = k.road.pos(d, left, -0.053)
        self.height_at = k.height_at
        # Parked vehicles and tent pads slope with the apron. Keep the walkway and signs level.
        self.u_grade = self.v_grade = 0
        if follow_grade:
            g = k.road.s[k.road.index(d)]["g"] / 100
            self.u_grade, self.v_grade = g * math.cos(turn), -g * math.sin(turn)
            self.z = self.height_at(self.x, self.y) - 0.018
        self.a = k.road.s[k.road.index(d)]["h"] + turn
        self.c, self.s = math.cos(self.a), math.sin(self.a)

    def at(self, u, v, h):
        return (
            self.x + u * self.c - v * self.s,
            self.y + u * self.s + v * self.c,
            self.z + h + u * self.u_grade + v * self.v_grade,
        )

    def box(self, u, v, z, length, width, height, colour):
        self.art.box(self.at(u, v, z), (length, width, height), self.a, lin(colour))

    def label(self, message, u, v, h, size, width):
        # Triangulate the built-in typeface in the plane of the board. No textures or font download.
        curve = bpy.data.curves.new("Trail lettering", "FONT")
        curve.body = message
        curve.align_x = "CENTER"
        curve.resolution_u = 2
        obj = bpy.data.objects.new("Trail lettering", curve)
        bpy.context.scene.collection.objects.link(obj)
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            xs = [p.co.x for p in mesh.vertices]
            factor = min(size, width / (max(xs) - min(xs)))
            points = [
                self.at(u, v - p.co.x * factor, h + p.co.y * factor)
                for p in mesh.vertices
            ]
            for tri in mesh.loop_triangles:
                self.art.face([points[j] for j in tri.vertices], [lin(0xFFF3CC)] * 3)
        finally:
            evaluated.to_mesh_clear()
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.curves.remove(curve)

    def shade(self, u, v, length, width):
        def on_sand(x, y):
            px, py, _ = self.at(x, y, 0)
            return px, py, self.height_at(px, py) + 0.05

        centre = on_sand(u, v)
        rim = []
        for j in range(12):
            a = j * math.tau / 12
            rim.append(
                on_sand(u + 0.5 * length * math.cos(a), v + 0.5 * width * math.sin(a))
            )
        for a, b in zip(rim, rim[1:] + rim[:1]):
            self.art.face([a, b, centre], [lin(0xA67961), lin(0xA67961), lin(0x392034)])


def trail(k, art, d, left, name):
    t = Site(k, art, d, left, math.copysign(0.36, left))
    for side in (-0.94, 0.94):
        t.box(0.14, side, -0.14, 0.16, 0.16, 1.88, 0x4B332A)
    t.box(0, 0, 0.92, 0.19, 2.95, 0.83, 0x3C211B)
    t.box(-0.105, 0, 0.978, 0.045, 2.85, 0.72, 0xF9DC9F)
    t.box(-0.142, 0, 1.007, 0.05, 2.78, 0.67, 0x743E24)
    t.label(name, -0.18, 0, 1.226, 0.405, 2.45)
    t.shade(-0.4, 0.22, 1.74, 3.12)


def entrance(k, art):
    t = Site(k, art, 105, -9, -0.39)
    t.shade(-1, 0.74, 3.73, 7.28)
    for v, w, n in ((0, 6.4, 3), (-2.65, 1.14, 11)):
        for row in range(n):
            size = w / (2 if w < 2 else 8)
            j = 0
            while j < w - 0.05:
                length = min(w - j, size * (0.56 if j == 0 and row % 2 else 1))
                t.box(
                    0.016 * (row % 3),
                    v - w * 0.5 + j + length * 0.5,
                    -0.11 + row * 0.276,
                    1.14 if w < 2 else 0.93,
                    length - 0.017,
                    0.27,
                    (0xBF8056, 0xDEAE7A, 0x855349, 0xD89A60, 0xBB8759)[
                        (row + int(j * 4)) % 5
                    ],
                )
                j += length
    t.box(0, -2.65, 2.925, 1.32, 1.3, 0.12, 0xCFAB7E)
    t.box(0.04, 0.46, 0.7, 0.54, 5.23, 1.77, 0x5C321D)
    for j in range(5):
        t.box(
            -0.265,
            0.46,
            0.73 + j * 0.337,
            0.13,
            5.26,
            0.328,
            0x70402A if j % 2 else 0x7D462B,
        )
    t.box(0, 0.46, 2.47, 0.77, 5.41, 0.14, 0x4C2920)
    t.label("Joshua Tree", -0.36, 0.46, 1.55, 0.87, 4.75)
    t.label("NATIONAL PARK", -0.36, 0.46, 1.025, 0.423, 4.14)
    t.box(-0.635, -2.65, 1.44, 0.16, 0.79, 1.19, 0x352B25)
    for j in range(4):
        t.box(-0.73, -2.65, 1.59 + 0.24 * j, 0.04, 0.38 + 0.097 * j, 0.23, 0xA25928)
    t.box(-0.77, -2.65, 1.75, 0.05, 0.072, 0.57, 0xF2C481)
    for side in (-1, 1):
        t.box(
            -0.77, -2.65 + 0.106 * side, 1.99 + 0.08 * side, 0.05, 0.18, 0.066, 0xF2C481
        )
        t.box(
            -0.77, -2.65 + 0.19 * side, 1.99 + 0.08 * side, 0.05, 0.065, 0.18, 0xF2C481
        )


def wheels(t, u, v, r):
    # A tire, sidewall and recessed hub on both sides of the axle.
    for side in (-1, 1):
        for inner, outer, depth, tint in (
            (0, 0.38, 0.22, 0xB2A89C),
            (0.38, 0.67, 0.22, 0x565459),
            (0.67, 1, 0.22, 0x272126),
        ):

            def pt(j, ratio, d, side=side):
                a = j * math.tau / 12
                return t.at(
                    u + r * ratio * math.cos(a),
                    side * (v + d),
                    r * (1 + ratio * math.sin(a)),
                )

            for j in range(12):
                face = [
                    pt(j, inner, depth),
                    pt(j + 1, outer, depth),
                    pt(j, outer, depth),
                ]
                if inner:
                    face.insert(1, pt(j + 1, inner, depth))
                t.art.face(face, [lin(tint)] * len(face))
                if outer == 1:
                    t.art.face(
                        [
                            pt(j, 1, -0.12),
                            pt(j + 1, 1, -0.12),
                            pt(j + 1, 1, depth),
                            pt(j, 1, depth),
                        ],
                        [lin(tint)] * 4,
                    )


def vehicle(k, art, d, left, turn, tint, camper=False):
    t = Site(k, art, d, left, turn, follow_grade=True)
    length = 5.96 if camper else 4.33
    w = 1.11 if camper else 0.92
    half = length * 0.5
    t.shade(-0.42, 0.28, length + 1.17, w * 2 + 1.14)
    for sign in (-1, 1):
        t.box(sign * (half - 0.92), 0, 0.283, 0.18, w * 1.96, 0.14, 0x25232C)
        wheels(t, sign * (half - 0.92), w - 0.18, 0.407 if camper else 0.339)
    t.box(0, 0, 0.38, length, 2 * w, 0.61, tint)
    t.box(0, 0, 0.34, length + 0.1, 2 * w + 0.04, 0.173, 0x3A373B)
    t.box(0.07, 0, 0.96, length - 1.56, w * 1.88, 0.57, 0x324356)
    t.box(0.1, 0, 1.52, length - 1.86, w * 1.9, 0.12, tint)
    for side in (-1, 1):
        t.box(0.13, side * w * 0.949, 0.98, 0.132, 0.052, 0.55, tint)
        t.box(-half - 0.018, side * w * 0.7, 0.72, 0.084, 0.48, 0.17, 0xFFDFAC)
        t.box(-half + 0.86, side * (w + 0.084), 1.08, 0.15, 0.27, 0.125, 0x3D3836)
        t.box(half + 0.028, side * w * 0.79, 0.58, 0.063, 0.23, 0.32, 0xC4361C)
    t.box(-half - 0.04, 0, 0.59, 0.098, w * 0.91, 0.27, 0x343437)
    t.box(-half - 0.121, 0, 0.47, 0.05, 0.43, 0.19, 0xDBD6C0)
    if not camper:
        return
    t.box(0.84, 0, 0.88, 4.55, 2.51, 2.15, 0xFFF0D8)
    t.box(-0.36, 0, 2.07, 5.91, 2.59, 0.93, 0xFFF4E3)
    t.box(0.02, 0, 3, 5.84, 2.64, 0.127, 0xC7BDA9)
    t.box(0.87, 0.07, 3.11, 1.41, 1.18, 0.26, 0xD6C9B6)
    t.box(-3.34, 0, 2.36, 0.066, 1.87, 0.39, 0x2F424D)
    t.box(-2.05, 0, 1.22, 0.15, 2.09, 0.79, 0x324C57)
    for side in (-1, 1):
        # The cab sits under the berth. Glaze the sides up to its underside.
        t.box(-1.87, side * 1.054, 1.035, 0.89, 0.09, 1.04, 0xF4DABA)
        t.box(-1.87, side * 1.11, 1.133, 0.712, 0.063, 0.824, 0x426074)
        t.box(-0.838, side * 1.438, 1.62, 0.16, 0.08, 0.043, 0x37383C)
        t.box(0.79, side * 1.26, 1.14, 4.56, 0.065, 0.25, 0x77504B)
        t.box(0.79, side * 1.26, 1.46, 4.56, 0.066, 0.09, 0xDF933F)
        t.box(1.33, side * 1.29, 1.83, 2.47, 0.088, 0.89, 0x3D3E49)
        t.box(1.33, side * 1.36, 1.92, 2.26, 0.078, 0.71, 0x64798B)
        t.box(1.12, side * 1.41, 1.85, 0.07, 0.05, 0.83, 0x353337)
        t.box(-0.63, side * 1.317, 0.72, 0.87, 0.08, 1.98, 0xCCBDA6)
        t.box(-0.63, side * 1.37, 1.84, 0.62, 0.064, 0.63, 0x485565)
        t.box(0.8, side * 1.31, 2.87, 4.58, 0.16, 0.15, 0x584B41)


def camp_pad(k, art, d, left, turn, colour):
    t = Site(k, art, d, left, turn, follow_grade=True)
    t.shade(-0.21, 0.16, 5.35, 4.22)
    # Weather shell, black storm skirt and stitched pole sleeves meeting in the crown.
    for j in range(12):

        def pole(a, h):
            r = 0.18 + 0.82 * math.sqrt(1 - h * h)
            angle = a * math.pi / 6
            return t.at(
                r * 1.98 * math.cos(angle), r * 1.62 * math.sin(angle), h * 1.81
            )

        for low, high in ((0, 0.15), (0.15, 0.5), (0.5, 0.78), (0.78, 0.96), (0.96, 1)):
            face = [pole(j, low), pole(j + 1, low), pole(j + 1, high), pole(j, high)]
            value = colour if low < 0.96 else 0xFAD17B
            if low == 0 or (j in (5, 6) and high <= 0.78):
                value = 0x423539
            tint = lin(value)
            shadow = tuple(v * 0.57 for v in tint[:3]) + (1,)
            art.face(face, [shadow, shadow, tint, tint] if low == 0 else [tint] * 4)
            if j % 3 == 2:
                art.face(
                    [
                        pole(j, low),
                        pole(j + 0.065, low),
                        pole(j + 0.065, high),
                        pole(j, high),
                    ],
                    [lin(0x392F3A)] * 4,
                )
        art.face([pole(j, 1), pole(j + 1, 1), t.at(0, 0, 1.84)], [lin(0xFFDA81)] * 3)
    # Picnic furniture and a dark fire ring.
    t.shade(3.13, 0.04, 3.7, 2.22)
    for side in (-1, 1):
        t.box(3.27 + 0.71 * side, 0, -0.17, 0.18, 1.73, 0.63, 0x975F49)
        t.box(3.27 + 0.71 * side, 0, 0.45, 0.18, 0.56, 0.32, 0x975F49)
        t.box(3.27, 0.87 * side, 0.44, 2.32, 0.35, 0.1, 0xE8B380)
    t.box(3.27, 0, 0.76, 2.47, 0.91, 0.12, 0xEADBBD)
    t.box(3.68, 0.1, 0.88, 0.56, 0.53, 0.4, 0x39666A)
    t.box(3.68, 0.1, 1.28, 0.59, 0.56, 0.09, 0xFAEBCB)
    t.box(-2.45, 1, -0.2, 0.19, 0.19, 1.11, 0x553E31)
    t.box(-2.45, 1, 0.89, 0.68, 0.6, 0.27, 0x342832)
    art.tube(
        t.at(1.68, 2.47, 0),
        0.42,
        0.42,
        0.31,
        lin(0x341E19),
        lin(0x784335),
        12,
        lin(0x2D1D21),
    )


def crossing(k, art):
    bridge = Site(k, art, 17652, -13)
    for j in range(40):
        bridge.box(
            0,
            -6.2 + 0.319 * j,
            -0.026,
            1.79,
            0.302,
            0.135,
            (0xD59856, 0xBB8047, 0xE2B56C)[j % 3],
        )
    for side in (-1, 1):
        bridge.box(0.84 * side, 0, -0.23, 0.17, 12.96, 0.256, 0x714A32)
        bridge.box(0.84 * side, 0, 0.098, 0.163, 12.96, 0.123, 0xC98B48)
        for j in range(-3, 4):
            bridge.box(0.79 * side, j * 1.92, -0.98, 0.19, 0.21, 1.03, 0x533726)
    for start in (17630, 17656):
        for j in range(7):
            d = start + j * 2.48
            post = Site(k, art, d, -6.4)
            post.box(0, 0, -0.33, 0.18, 0.21, 1.19, 0x744322)
            if j < 6:
                for h in (0.28, 0.64):
                    post.box(1.24, 0, h - 0.06, 2.58, 0.17, 0.13, 0xD79650)
    trail(k, art, 17647, -7.93, "CHOLLA GARDEN")
    plaque = Site(k, art, 17656, -8.3, 0.46)
    for v in (-0.87, 0.87):
        plaque.box(0, v, -0.73, 0.1, 0.11, 1.61, 0x3B3026)
    for x, y, w, z, tint in (
        (0, 0, 2.21, 1.07, 0x39281E),
        (-0.09, 0, 2.03, 0.91, 0xF3D6A1),
        (-0.17, 0.57, 0.72, 0.59, 0x91804C),
        (-0.17, -0.46, 0.97, 0.59, 0x985636),
    ):
        plaque.box(x, y, 1.1 - z * 0.5, 0.103, w, z, tint)


def campground(k, art):
    entrance(k, art)
    trail(k, art, 4261, -7.76, "HIDDEN VALLEY")
    trail(k, art, 9807, 8.1, "SKULL ROCK")
    trail(k, art, 12387, -7.67, "JUMBO ROCKS")
    trail(k, art, 22334, 7.7, "PINTO BASIN")
    crossing(k, art)
    vehicle(k, art, 12395, -10, 0.28, 0xD1B99B, True)
    for d, left, a, c in (
        (4288, 9, 0.21, 0x517F86),
        (4296, 11, 0.52, 0xDB9B54),
        (4302, 10, 0.49, 0xEEE1CA),
        (12414, -8.47, 0.24, 0x42767E),
        (12427, 11, -0.49, 0xB55133),
        (22348, 10, 0.47, 0x6A8085),
    ):
        vehicle(k, art, d, left, a, c)
    for d, left, a, c in (
        (12386, -15.4, 0.41, 0xF67D22),
        (12396, -17, -0.22, 0x2CA6A5),
        (12404, -10, 0.23, 0xEEAC28),
        (12419, -16, -0.53, 0xBC5140),
        (12436, 17, 0.68, 0x249585),
        (12440, -10, -0.27, 0xD56628),
    ):
        camp_pad(k, art, d, left, a, c)
    for d in (4272, 12396):
        Site(k, art, d, 10.64).shade(1.74, -1.28, 1.62, 0.87)
    for start, left in (
        (92, -5.66),
        (4275, 5.17),
        (9808, 5.46),
        (12384, -5.78),
        (22323, 5.51),
    ):
        for j in (0, 1, 2, 3, 7, 8, 9):
            post = Site(k, art, start + 3.44 * j, left)
            post.shade(-0.21, 0.18, 0.93, 0.53)
            post.box(0, 0, -0.17, 0.215, 0.22, 0.91, 0x6C442C)
            post.box(0, 0, 0.55, 0.229, 0.23, 0.08, 0xF2DCA4)
