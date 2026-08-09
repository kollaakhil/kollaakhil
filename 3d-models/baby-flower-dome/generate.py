#!/usr/bin/env python3
"""
Generates baby-flower-dome.stl: a chunky, single-piece "flower dome" toy
sized for the AnyCubic Cobra 3 (or any FDM printer).

Shape: a hemisphere-like dome with N_BUMPS smooth petal ridges running
from the flat base up to a single rounded apex. The flat base sits on
the print bed and the radius shrinks monotonically toward the top, so
the whole part prints support-free.

No external dependencies (pure stdlib: math + struct).
"""

import math
import struct

# ---- Design parameters (millimeters) ----------------------------------
R_BASE = 34.0      # equatorial (base) radius before petal modulation
HEIGHT = 34.0       # dome height (pole tip above the base plane)
BUMP_AMOUNT = 0.18  # petal depth as a fraction of R_BASE
N_BUMPS = 8         # number of petals around the dome
N_PHI = 72          # segments around
N_THETA = 48        # rings from base to near-apex
T_MAX = 0.995       # last ring parameter before the apex point (avoids a
                    # degenerate zero-radius ring coinciding with the apex)

OUT_PATH = "baby-flower-dome.stl"


def radius(t, phi):
    """t in [0,1]: 0 = base, 1 = apex. Returns dome radius at (t, phi)."""
    profile = math.sqrt(max(0.0, 1.0 - t * t))  # true hemisphere profile
    petal = 1.0 + BUMP_AMOUNT * math.cos(N_BUMPS * phi)
    return R_BASE * profile * petal


def point(t, phi):
    r = radius(t, phi)
    z = HEIGHT * t
    return (r * math.cos(phi), r * math.sin(phi), z)


def build_mesh():
    # ring[i][j] = vertex at t_i, phi_j
    ts = [T_MAX * i / N_THETA for i in range(N_THETA + 1)]  # 0 .. T_MAX
    phis = [2.0 * math.pi * j / N_PHI for j in range(N_PHI)]

    rings = [[point(t, phi) for phi in phis] for t in ts]
    apex = (0.0, 0.0, HEIGHT)
    base_center = (0.0, 0.0, 0.0)

    # An interior reference point used to orient every triangle's normal
    # outward: normal . (centroid - interior_point) must be > 0.
    interior_point = (0.0, 0.0, HEIGHT * 0.35)

    triangles = []  # list of (v0, v1, v2)

    def add_tri(v0, v1, v2):
        a = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
        b = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
        n = (a[1] * b[2] - a[2] * b[1],
             a[2] * b[0] - a[0] * b[2],
             a[0] * b[1] - a[1] * b[0])
        cx = (v0[0] + v1[0] + v2[0]) / 3.0
        cy = (v0[1] + v1[1] + v2[1]) / 3.0
        cz = (v0[2] + v1[2] + v2[2]) / 3.0
        d = (n[0] * (cx - interior_point[0]) +
             n[1] * (cy - interior_point[1]) +
             n[2] * (cz - interior_point[2]))
        if d < 0:
            v1, v2 = v2, v1
        triangles.append((v0, v1, v2))

    # Side wall: connect ring i to ring i+1 all the way up.
    for i in range(N_THETA):
        for j in range(N_PHI):
            j2 = (j + 1) % N_PHI
            v00 = rings[i][j]
            v01 = rings[i][j2]
            v10 = rings[i + 1][j]
            v11 = rings[i + 1][j2]
            add_tri(v00, v01, v11)
            add_tri(v00, v11, v10)

    # Bottom cap: fan from base_center to ring 0.
    for j in range(N_PHI):
        j2 = (j + 1) % N_PHI
        add_tri(base_center, rings[0][j2], rings[0][j])

    # Top cap: fan from last ring to apex.
    last = rings[N_THETA]
    for j in range(N_PHI):
        j2 = (j + 1) % N_PHI
        add_tri(last[j], last[j2], apex)

    return triangles


def write_binary_stl(triangles, path):
    with open(path, "wb") as f:
        header = b"baby-flower-dome toy - generated for AnyCubic Cobra 3"
        header = header[:80].ljust(80, b" ")
        f.write(header)
        f.write(struct.pack("<I", len(triangles)))
        for v0, v1, v2 in triangles:
            a = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
            b = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
            n = (a[1] * b[2] - a[2] * b[1],
                 a[2] * b[0] - a[0] * b[2],
                 a[0] * b[1] - a[1] * b[0])
            length = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
            n = (n[0] / length, n[1] / length, n[2] / length)
            f.write(struct.pack("<3f", *n))
            for v in (v0, v1, v2):
                f.write(struct.pack("<3f", *v))
            f.write(struct.pack("<H", 0))


if __name__ == "__main__":
    tris = build_mesh()
    write_binary_stl(tris, OUT_PATH)
    diameter_max = 2 * R_BASE * (1 + BUMP_AMOUNT)
    diameter_min = 2 * R_BASE * (1 - BUMP_AMOUNT)
    print(f"Wrote {OUT_PATH}: {len(tris)} triangles")
    print(f"Widest diameter (petal tip-to-tip): {diameter_max:.1f} mm")
    print(f"Narrowest diameter (petal valleys):  {diameter_min:.1f} mm")
    print(f"Height: {HEIGHT:.1f} mm")
