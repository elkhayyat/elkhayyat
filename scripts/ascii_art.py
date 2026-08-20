#!/usr/bin/env python3
"""Turn a portrait into the monospace ASCII art used by the neofetch card.

    python3 scripts/ascii_art.py avatar.png --width 38 > assets/ascii_art.txt

Characters are roughly twice as tall as they are wide, so the image is squashed
vertically by ``--aspect`` before each pixel becomes one character.
"""

import argparse
import sys

from PIL import Image, ImageEnhance, ImageOps

# Dark -> light. Dense glyphs carry the shadows, spaces carry the highlights.
RAMP = "@%#*+=-:. "


def render(path, width, aspect, contrast, gamma, invert):
    img = Image.open(path).convert("L")
    img = ImageOps.autocontrast(img, cutoff=1)
    if contrast != 1.0:
        img = ImageEnhance.Contrast(img).enhance(contrast)

    height = max(1, round(width * img.height / img.width * aspect))
    img = img.resize((width, height), Image.LANCZOS)

    px = img.load()
    steps = len(RAMP) - 1
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            v = px[x, y] / 255.0
            v = v ** gamma
            if invert:
                v = 1.0 - v
            row.append(RAMP[round(v * steps)])
        rows.append("".join(row).rstrip())
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image")
    p.add_argument("--width", type=int, default=38)
    p.add_argument("--aspect", type=float, default=0.5)
    p.add_argument("--contrast", type=float, default=1.3)
    p.add_argument("--gamma", type=float, default=1.0)
    p.add_argument("--invert", action="store_true", help="dense glyphs on the lights instead of the darks")
    args = p.parse_args()

    for row in render(args.image, args.width, args.aspect, args.contrast, args.gamma, args.invert):
        sys.stdout.write(row + "\n")


if __name__ == "__main__":
    main()
