#!/usr/bin/env python3
"""Remove Doubao's bottom-right stamp and resize the six faces.

The stamp is white text on whatever is behind it, so we find the bright pixels in
the bottom-right corner, grow the box a little, and cover it with a mirrored copy
of the pixels just to its left. On the rug and the ceiling that is exact; on stone
it reads as more stone.

    tools/dewatermark.py /tmp/doubao-faces panos/atrium 1024
"""
import os
import sys

from PIL import Image, ImageFilter

FACES = ("front", "right", "back", "left", "top", "bottom")


def stamp_box(im):
    """Doubao always stamps the same corner; the text is bright on any backdrop."""
    w, h = im.size
    return (w - 300, h - 125, w - 8, h - 8)


def patch(im, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    src = im.crop((x0 - w - 4, y0, x0 - 4, y1)).transpose(Image.FLIP_LEFT_RIGHT)
    src = src.filter(ImageFilter.GaussianBlur(1.2))
    im.paste(src, (x0, y0))
    return im


def main():
    src_dir, out_dir, size = sys.argv[1], sys.argv[2], int(sys.argv[3])
    os.makedirs(out_dir, exist_ok=True)
    for name in FACES:
        im = Image.open(f"{src_dir}/{name}.png").convert("RGB")
        box = stamp_box(im)
        if box:
            im = patch(im, box)
        im = im.resize((size, size), Image.LANCZOS)
        im.save(f"{out_dir}/{name}.jpg", quality=95, subsampling=0)
        print(f"{name}: stamp {box} -> {out_dir}/{name}.jpg")


if __name__ == "__main__":
    main()
