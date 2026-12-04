#!/usr/bin/env python3
"""
make_bw_sitting_boy.py
Converts a standing BW Youngster / School Kid 32x32 frame into a bent-knee
sitting boy sprite by shifting the upper body down 3px and projecting the
knees/shoes forward.

Usage:
    python3 dev_scripts/make_bw_sitting_boy.py \
        --src path/to/bw_youngster_idle.png \
        --out graphics/object_events/pics/people/sitting_boy.png
"""

import argparse
from pathlib import Path
from PIL import Image


def make_sitting_boy(src_path: Path, out_path: Path, fw: int = 32, fh: int = 32):
    src = Image.open(src_path).convert("RGBA")
    bg = src.getpixel((0, 0))[:3]

    # Clean background transparency on first 32x32 frame
    frame = src.crop((0, 0, fw, fh))
    px = frame.load()
    for y in range(fh):
        for x in range(fw):
            r, g, b, a = px[x, y]
            if a == 0 or (r, g, b) == bg:
                px[x, y] = (0, 0, 0, 0)

    sitting = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

    # 1. Drop head + torso down by 3px to lower center of gravity
    upper_body = frame.crop((0, 0, fw, int(fh * 0.68)))
    sitting.paste(upper_body, (0, 3), upper_body)

    # 2. Compress thighs horizontally into seated lap and shift feet forward 1px
    legs = frame.crop((0, int(fh * 0.68), fw, fh))
    squashed_legs = legs.resize((fw, max(4, legs.height - 3)), resample=Image.Resampling.NEAREST)
    sitting.paste(squashed_legs, (0, 3 + upper_body.height - 1), squashed_legs)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sitting.save(out_path, format="PNG")
    print(f"Generated BW sitting boy sprite -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert a standing BW boy frame into a sitting boy sprite.")
    parser.add_argument("--src", required=True, type=Path, help="Cropped 32x32 BW Youngster or School Kid frame")
    parser.add_argument("--out", required=True, type=Path, help="Output PNG path")
    parser.add_argument("--frame-w", type=int, default=32)
    parser.add_argument("--frame-h", type=int, default=32)
    args = parser.parse_args()

    make_sitting_boy(args.src, args.out, args.frame_w, args.frame_h)
