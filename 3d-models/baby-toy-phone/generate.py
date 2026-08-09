#!/usr/bin/env python3
"""
Generates baby-toy-phone.stl: a chunky toy mobile phone for a small child,
sized for the AnyCubic Cobra 3 (or any FDM printer).

Shape: a thick rounded-rectangle handset with a recessed screen, an
earpiece groove, and a 3x4 grid of big domed press-buttons. The back is
flat (prints straight on the bed) and every feature on the top face is a
smooth dome or a soft-walled recess, so the whole part prints support-free.

Construction: the solid is two heightmap surfaces (top and bottom) sampled
on a radial grid over the rounded-rectangle footprint, stitched together by
a vertical side wall. The footprint is convex, so the radial (star-shaped)
parametrization covers it exactly once and the result is a closed manifold.

No external dependencies (pure stdlib: math + struct).
"""

import math
import struct

# ---- Body (millimeters) -----------------------------------------------
HALF_W = 29.0        # half width  (x)
HALF_L = 52.5        # half length (y)
THICK = 18.0         # total thickness
CORNER_R = 12.0      # footprint corner radius
EDGE_R = 4.0         # round-over along the top perimeter
CHAMFER_R = 1.5      # chamfer along the bottom perimeter

# ---- Screen -----------------------------------------------------------
SCREEN_CY = 28.0
SCREEN_HW = 22.0
SCREEN_HL = 15.0
SCREEN_R = 5.0
SCREEN_DEPTH = 1.5
SCREEN_BLEND = 2.0   # how far in from the screen border it reaches depth

# ---- Earpiece groove --------------------------------------------------
EAR_CY = 47.2
EAR_HW = 12.0
EAR_HL = 2.0
EAR_DEPTH = 1.2
EAR_BLEND = 1.2

# ---- Keypad -----------------------------------------------------------
BTN_COLS = (-16.0, 0.0, 16.0)
BTN_ROWS = (-2.0, -15.0, -28.0, -41.0)
BTN_R = 5.5
BTN_H = 3.0
BTN_FLAT = 1.25      # profile exponent; lower = flatter-topped button

# ---- Mesh resolution --------------------------------------------------
N_DIR = 280          # rays around the footprint
N_INNER_TOP = 100    # interior rings on the top surface
N_INNER_BOT = 8      # interior rings on the bottom surface
# Ring positions inside the perimeter bands, given as inward distances from
# the outline. Denser near the outline where the curvature is highest.
TOP_BAND = (4.0, 3.35, 2.8, 2.3, 1.85, 1.45, 1.1, 0.8, 0.55, 0.35, 0.2, 0.08, 0.0)
BOT_BAND = (1.5, 1.2, 0.9, 0.6, 0.35, 0.15, 0.0)

OUT_PATH = "baby-toy-phone.stl"


# ---- Helpers ----------------------------------------------------------

def sd_round_rect(x, y, hw, hl, r):
    """Signed distance to a rounded rectangle; negative inside."""
    qx = abs(x) - (hw - r)
    qy = abs(y) - (hl - r)
    outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
    return outside + min(max(qx, qy), 0.0) - r


def body_depth(x, y):
    """Inward distance from (x, y) to the body outline; positive inside."""
    return -sd_round_rect(x, y, HALF_W, HALF_L, CORNER_R)


def smoothstep(e0, e1, x):
    if e0 == e1:
        return 0.0
    t = (x - e0) / (e1 - e0)
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def fillet_drop(d, r):
    """Quarter-round profile: drops by r at d=0, flush by d=r."""
    if d >= r:
        return 0.0
    d = max(0.0, d)
    return r - math.sqrt(max(0.0, r * r - (r - d) ** 2))


def top_height(x, y):
    z = THICK
    z -= fillet_drop(body_depth(x, y), EDGE_R)

    sd = sd_round_rect(x - 0.0, y - SCREEN_CY, SCREEN_HW, SCREEN_HL, SCREEN_R)
    z -= SCREEN_DEPTH * smoothstep(0.0, -SCREEN_BLEND, sd)

    sd = sd_round_rect(x - 0.0, y - EAR_CY, EAR_HW, EAR_HL, EAR_HL)
    z -= EAR_DEPTH * smoothstep(0.0, -EAR_BLEND, sd)

    for by in BTN_ROWS:
        for bx in BTN_COLS:
            t = math.hypot(x - bx, y - by) / BTN_R
            if t < 1.0:
                z += BTN_H * (1.0 - t * t) ** BTN_FLAT
    return z


def bottom_height(x, y):
    return fillet_drop(body_depth(x, y), CHAMFER_R)


# ---- Radial grid over the footprint -----------------------------------

def boundary_radius(dx, dy):
    """Distance from the origin to the outline along direction (dx, dy)."""
    lo, hi = 0.0, 200.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if sd_round_rect(mid * dx, mid * dy, HALF_W, HALF_L, CORNER_R) < 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def s_at_depth(dx, dy, radius, depth):
    """Fraction s along the ray where the inward distance equals `depth`."""
    lo, hi = 0.0, 1.0  # depth decreases monotonically as s grows
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if body_depth(mid * radius * dx, mid * radius * dy) > depth:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ring_fractions(dx, dy, radius, n_inner, band):
    """s values from the centre out to the outline, for one ray."""
    s_band = [s_at_depth(dx, dy, radius, d) for d in band]
    s_inner_end = s_band[0]
    fracs = [s_inner_end * i / n_inner for i in range(n_inner + 1)]
    fracs.extend(s_band[1:])
    return fracs


def build_surface(height_fn, dirs, radii, n_inner, band):
    """Rows of vertices, innermost ring first, for one heightmap surface."""
    rows = []
    per_ray = [ring_fractions(dx, dy, r, n_inner, band)
               for (dx, dy), r in zip(dirs, radii)]
    n_rings = len(per_ray[0])
    for i in range(1, n_rings):  # ring 0 is the centre point, handled by a fan
        row = []
        for j, ((dx, dy), r) in enumerate(zip(dirs, radii)):
            s = per_ray[j][i]
            x, y = s * r * dx, s * r * dy
            row.append((x, y, height_fn(x, y)))
        rows.append(row)
    return rows


# ---- Mesh assembly ----------------------------------------------------

def build_mesh():
    dirs = []
    for j in range(N_DIR):
        a = 2.0 * math.pi * j / N_DIR
        dirs.append((math.cos(a), math.sin(a)))
    radii = [boundary_radius(dx, dy) for dx, dy in dirs]

    top_rows = build_surface(top_height, dirs, radii, N_INNER_TOP, TOP_BAND)
    bot_rows = build_surface(bottom_height, dirs, radii, N_INNER_BOT, BOT_BAND)

    top_centre = (0.0, 0.0, top_height(0.0, 0.0))
    bot_centre = (0.0, 0.0, bottom_height(0.0, 0.0))

    tris = []

    def strip(rows, flip):
        """Quad strips between consecutive rings."""
        for i in range(len(rows) - 1):
            a, b = rows[i], rows[i + 1]
            for j in range(N_DIR):
                k = (j + 1) % N_DIR
                if flip:
                    tris.append((a[j], b[k], b[j]))
                    tris.append((a[j], a[k], b[k]))
                else:
                    tris.append((a[j], b[j], b[k]))
                    tris.append((a[j], b[k], a[k]))

    def fan(centre, row, flip):
        for j in range(N_DIR):
            k = (j + 1) % N_DIR
            if flip:
                tris.append((centre, row[k], row[j]))
            else:
                tris.append((centre, row[j], row[k]))

    # Top surface: normals point up (+z), so wind counter-clockwise seen from above.
    fan(top_centre, top_rows[0], flip=False)
    strip(top_rows, flip=False)

    # Bottom surface: normals point down, so the winding is mirrored.
    fan(bot_centre, bot_rows[0], flip=True)
    strip(bot_rows, flip=True)

    # Side wall joining the two outermost rings, wound so normals face outward.
    top_edge, bot_edge = top_rows[-1], bot_rows[-1]
    for j in range(N_DIR):
        k = (j + 1) % N_DIR
        tris.append((bot_edge[j], top_edge[k], top_edge[j]))
        tris.append((bot_edge[j], bot_edge[k], top_edge[k]))

    return tris


def write_binary_stl(triangles, path):
    with open(path, "wb") as f:
        f.write(b"baby toy phone - generated for AnyCubic Cobra 3"[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(triangles)))
        for v0, v1, v2 in triangles:
            ax, ay, az = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
            bx, by, bz = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
            nx, ny, nz = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
            length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            f.write(struct.pack("<3f", nx / length, ny / length, nz / length))
            for v in (v0, v1, v2):
                f.write(struct.pack("<3f", *v))
            f.write(struct.pack("<H", 0))


if __name__ == "__main__":
    tris = build_mesh()
    write_binary_stl(tris, OUT_PATH)
    print(f"Wrote {OUT_PATH}: {len(tris)} triangles")
    print(f"Body: {2 * HALF_W:.0f} x {2 * HALF_L:.0f} x {THICK:.0f} mm")
    print(f"Buttons: {len(BTN_COLS) * len(BTN_ROWS)} domes, "
          f"{2 * BTN_R:.0f} mm across, {BTN_H:.1f} mm proud")
