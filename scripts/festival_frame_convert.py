#!/usr/bin/env python3
"""Convert 16:9 decorative frame PNGs to 4:3 app frames without cropping the edge decorations.

A typical mobile home header is ~4:3 and uses BoxFit.cover, so a 16:9 frame would lose ~12% on each side.
This keeps the left half flush left and the right half flush right on a 4:3 canvas (dropping the empty
middle band), resizes to 1024x774, then quantizes to 256 colours (~1 MB -> ~250-320 KB, visually the same).

Usage (needs Pillow; numpy not required):
    python3 festival_frame_convert.py <src.png> <dst.png> [<src2.png> <dst2.png> ...]
Check the result on the brand blue (15,83,170) before copying into assets: decorations that cross the
middle of the original (e.g. a long garland across the top) can overlap at the seam.
"""
import sys

from PIL import Image

W, H = 1024, 774


def convert(src: str, dst: str) -> None:
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    target_w = round(h * W / H)
    half = w // 2
    canvas = Image.new('RGBA', (target_w, h), (0, 0, 0, 0))
    canvas.alpha_composite(im.crop((0, 0, half, h)), (0, 0))
    canvas.alpha_composite(im.crop((half, 0, w, h)), (target_w - (w - half), 0))
    canvas = canvas.resize((W, H), Image.LANCZOS)
    canvas.quantize(colors=256, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG).save(dst, optimize=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or len(args) % 2:
        sys.exit(__doc__)
    for src, dst in zip(args[0::2], args[1::2]):
        convert(src, dst)
        print('ok', dst)
