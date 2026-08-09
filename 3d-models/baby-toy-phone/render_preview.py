#!/usr/bin/env python3
"""Renders baby-toy-phone.stl to a shaded PNG preview (pure stdlib)."""

import math
import struct
import zlib

STL = "baby-toy-phone.stl"
OUT = "preview.png"
W, H, SS = 760, 1000, 2          # output size and supersample factor
AZ, EL = math.radians(26), math.radians(30)
LIGHT = (-0.35, -0.45, 0.82)

BODY = (0x3E, 0x8E, 0xDE)        # blue shell
BUTTON = (0xFF, 0xC3, 0x3D)      # yellow buttons
SCREEN = (0x1E, 0x4B, 0x5E)      # dark screen
BG = (0xF6, 0xF3, 0xEE)

# feature bounds, mirroring generate.py
THICK, SCREEN_CY, SCREEN_HW, SCREEN_HL = 18.0, 28.0, 22.0, 15.0
BTN_COLS, BTN_ROWS, BTN_R = (-16.0, 0.0, 16.0), (-2.0, -15.0, -28.0, -41.0), 5.5


def load(path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        out = []
        for _ in range(n):
            f.read(12)
            v = [struct.unpack("<3f", f.read(12)) for _ in range(3)]
            f.read(2)
            out.append(v)
        return out


def classify(cx, cy, cz):
    # Colour by each feature's footprint rather than by height, so button
    # rims get a clean circular edge instead of a threshold-dithered one.
    if cz > THICK - 0.01:
        for by in BTN_ROWS:
            for bx in BTN_COLS:
                if math.hypot(cx - bx, cy - by) < BTN_R:
                    return BUTTON
    if (abs(cx) < SCREEN_HW and abs(cy - SCREEN_CY) < SCREEN_HL
            and cz < THICK - 0.05):
        return SCREEN
    return BODY


def main():
    tris = load(STL)
    ca, sa = math.cos(AZ), math.sin(AZ)
    ce, se = math.cos(EL), math.sin(EL)

    def cam(p):
        x, y, z = p[0], p[1], p[2] - THICK * 0.5
        x1 = x * ca - y * sa
        y1 = x * sa + y * ca
        return (x1, y1 * ce - z * se, y1 * se + z * ce)

    faces = []
    for v0, v1, v2 in tris:
        c0, c1, c2 = cam(v0), cam(v1), cam(v2)
        ax, ay, az = c1[0] - c0[0], c1[1] - c0[1], c1[2] - c0[2]
        bx, by, bz = c2[0] - c0[0], c2[1] - c0[1], c2[2] - c0[2]
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / L, ny / L, nz / L
        if nz <= 0.0:
            continue
        lam = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])
        shade = 0.34 + 0.66 * lam
        base = classify((v0[0] + v1[0] + v2[0]) / 3.0,
                        (v0[1] + v1[1] + v2[1]) / 3.0,
                        (v0[2] + v1[2] + v2[2]) / 3.0)
        faces.append((c0, c1, c2, tuple(min(255, int(c * shade)) for c in base)))

    bw, bh = W * SS, H * SS
    xs = [p[0] for f in faces for p in f[:3]]
    ys = [p[1] for f in faces for p in f[:3]]
    scale = min((bw * 0.86) / (max(xs) - min(xs)), (bh * 0.86) / (max(ys) - min(ys)))
    ox = bw / 2.0 - (min(xs) + max(xs)) / 2.0 * scale
    oy = bh / 2.0 + (min(ys) + max(ys)) / 2.0 * scale

    color = [BG[0]] * (bw * bh), [BG[1]] * (bw * bh), [BG[2]] * (bw * bh)
    depth = [-1e30] * (bw * bh)

    for c0, c1, c2, col in faces:
        p = [(v[0] * scale + ox, -v[1] * scale + oy, v[2]) for v in (c0, c1, c2)]
        minx = max(0, int(min(v[0] for v in p)))
        maxx = min(bw - 1, int(max(v[0] for v in p)) + 1)
        miny = max(0, int(min(v[1] for v in p)))
        maxy = min(bh - 1, int(max(v[1] for v in p)) + 1)
        if minx > maxx or miny > maxy:
            continue
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = p
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        for py in range(miny, maxy + 1):
            yc = py + 0.5
            row = py * bw
            for px in range(minx, maxx + 1):
                xc = px + 0.5
                w0 = ((y1 - y2) * (xc - x2) + (x2 - x1) * (yc - y2)) / den
                if w0 < 0 or w0 > 1:
                    continue
                w1 = ((y2 - y0) * (xc - x2) + (x0 - x2) * (yc - y2)) / den
                if w1 < 0 or w1 > 1:
                    continue
                w2 = 1.0 - w0 - w1
                if w2 < 0:
                    continue
                z = w0 * z0 + w1 * z1 + w2 * z2
                idx = row + px
                if z > depth[idx]:
                    depth[idx] = z
                    color[0][idx], color[1][idx], color[2][idx] = col

    # box-filter down to the output size
    rows = []
    for y in range(H):
        row = bytearray([0])
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = (y * SS + dy) * bw + x * SS
                for dx in range(SS):
                    for ch in range(3):
                        acc[ch] += color[ch][base + dx]
            n = SS * SS
            row += bytes((acc[0] // n, acc[1] // n, acc[2] // n))
        rows.append(bytes(row))

    raw = b"".join(rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(OUT, "wb") as f:
        f.write(png)
    print(f"Wrote {OUT} ({len(png)} bytes) from {len(faces)} visible faces")


if __name__ == "__main__":
    main()
