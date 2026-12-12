#!/usr/bin/env python3
"""Six faces -> one equirectangular panorama, with the house transforms baked in.

Three things always have to happen before six faces become a sphere, and doing them
by hand is how the ceiling ended up rolled the wrong way:

1. resample the sphere into a 2:1 image (faces are used as they sit on disk, which
   is the orientation the viewer shows),
3. with --swap, also turn the sphere half a circle so it matches what the viewer
   shows (the viewer's yaw 0 is the face named "back").

By default the front face is the middle of the image, so when the front face holds
the door the door is centred and the seam runs through the wall behind you.

Flags:
  --swap          turn the sphere half a circle, to match the viewer's yaw 0
  --from-raw      rotate top and bottom 180 first, for a folder straight out of the
                  renderer, before tools/rotate-top-bottom.py has touched it

    tools/room-equirect.py panos/atrium panos/atrium/equirect.jpg
    tools/room-equirect.py panos/atrium-render /tmp/ref.jpg --from-raw
    tools/room-equirect.py panos/atrium /tmp/viewer.jpg --swap
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

SWAP = {"front": "back", "back": "front", "left": "right", "right": "left"}
FACES = ("front", "right", "back", "left", "top", "bottom")


def build(src, out, size=2048, swap=False, from_raw=False):
    tmp = tempfile.mkdtemp(prefix="faces-")
    for name in FACES:
        im = Image.open(f"{src}/{name}.jpg").convert("RGB")
        if from_raw and name in ("top", "bottom"):
            im = im.rotate(180)
        target = SWAP.get(name, name) if swap else name
        im.save(f"{tmp}/{target}.jpg", quality=95, subsampling=0)
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cube-to-equirect.py")
    subprocess.run([sys.executable, tool, tmp, out], check=True)
    im = Image.open(out).resize((size, size // 2), Image.LANCZOS)
    im.save(out, quality=95, subsampling=0)
    print("wrote", out, im.size)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    build(
        args[0],
        args[1],
        swap="--swap" in sys.argv,
        from_raw="--from-raw" in sys.argv,
    )
