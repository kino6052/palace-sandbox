#!/usr/bin/env python3
"""Rebuild an equirect from the six faces using Photo Sphere Viewer's own cube math.

That math is in vendor/psv/cubemap.js: for a direction (x, y, z) with
yaw = atan2(y, x) and pitch = asin(z), the cube faces hold

    front  (1,  u,  v)      right (-u,  1,  v)
    left   (u, -1,  v)      back  (-1, -u,  v)
    top    (-v,-u, -1)      bottom ( v,-u,  1)      [flipTopBottom = false]

so the inverse tells us which face and pixel a direction comes from. One picture
of the whole sphere shows whether the seams line up.

    tools/cube-to-equirect.py panos/atrium out.png [--roll DEG]
"""
import sys
import numpy as np
from PIL import Image

FACES = ["front", "right", "left", "back", "top", "bottom"]
ORDER = ["left", "right", "top", "bottom", "back", "front"]   # PSV texture slots


def load(folder, roll_deg=0):
    """Returns the six faces as arrays, top/bottom rolled by roll_deg."""
    imgs = {}
    for name in FACES:
        im = Image.open(f"{folder}/{name}.jpg").convert("RGB")
        if name in ("top", "bottom") and roll_deg:
            im = im.rotate(roll_deg, expand=False)
        imgs[name] = np.asarray(im, dtype=np.float32)
    return imgs


def sample(imgs, dirs):
    """dirs: (N,3) unit vectors -> (N,3) colours, via the dominant axis."""
    x, y, z = dirs[:, 0], dirs[:, 1], dirs[:, 2]
    ax, ay, az = np.abs(x), np.abs(y), np.abs(z)
    out = np.zeros((len(x), 3), dtype=np.float32)

    def take(mask, face, u, v):
        if not mask.any():
            return
        img = imgs[face]
        size = img.shape[0]
        px = np.clip(((u[mask] + 1) * 0.5 * (size - 1)).astype(int), 0, size - 1)
        py = np.clip(((v[mask] + 1) * 0.5 * (size - 1)).astype(int), 0, size - 1)
        out[mask] = img[py, px]

    sides = ax >= np.maximum(ay, az)
    front = sides & (x > 0)
    back = sides & (x <= 0)
    take(front, "front", y / ax, z / ax)
    take(back, "back", -y / ax, z / ax)

    horiz = (~sides) & (ay >= az)
    right = horiz & (y > 0)
    left = horiz & (y <= 0)
    take(right, "right", -x / ay, z / ay)
    take(left, "left", x / ay, z / ay)

    vert = (~sides) & (~horiz)
    top = vert & (z < 0)
    bottom = vert & (z >= 0)
    take(top, "top", -y / az, -x / az)
    take(bottom, "bottom", -y / az, x / az)
    return out


def build(folder, out, w=1536, h=768, roll=0):
    imgs = load(folder, roll)
    yaw = (np.linspace(0, 2 * np.pi, w, endpoint=False) - np.pi)
    pitch = (0.5 - (np.arange(h) + 0.5) / h) * np.pi
    Y, P = np.meshgrid(yaw, pitch)
    dirs = np.stack([np.cos(P) * np.cos(Y), np.cos(P) * np.sin(Y), -np.sin(P)], axis=-1).reshape(-1, 3)
    cols = sample(imgs, dirs).reshape(h, w, 3)
    Image.fromarray(cols.clip(0, 255).astype(np.uint8)).save(out)
    print("wrote", out)


if __name__ == "__main__":
    folder, out = sys.argv[1], sys.argv[2]
    roll = 0
    if "--roll" in sys.argv:
        roll = int(sys.argv[sys.argv.index("--roll") + 1])
    build(folder, out, roll=roll)
