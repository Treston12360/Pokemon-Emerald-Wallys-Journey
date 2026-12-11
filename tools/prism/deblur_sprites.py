#!/usr/bin/env python3
"""
deblur_sprites.py
Restores crisp, non-blurry 128x128 (4x4 grid of 32x32 frames) pixel-art PNGs
from upscaled / JPEG-compressed sprite sheets using nearest-neighbor sampling
and color quantization.

Usage:
    python3 deblur_sprites.py input1.jpg input2.jpg input3.jpg --out-dir clean_pngs/

(Brennan's script, 2026-12-04, sent for the JPEG/PNG sheets - kept as he sent it. Project Prism compared it with
tools/prism/jpeg_clean.py on the day-13 review.)
"""

import argparse
from pathlib import Path
from PIL import Image


def clean_pixel_sheet(src_path: Path, out_path: Path, target_w: int = 128, target_h: int = 128, colors: int = 16):
    img = Image.open(src_path).convert("RGBA")

    # 1. Sample exact pixel centers via NEAREST neighbor to eliminate blur/anti-aliasing
    crisp = img.resize((target_w, target_h), resample=Image.Resampling.NEAREST)

    # 2. Treat top-left pixel as transparent background key
    bg_r, bg_g, bg_b, _ = crisp.getpixel((0, 0))
    px = crisp.load()
    for y in range(target_h):
        for x in range(target_w):
            r, g, b, a = px[x, y]
            # Snap near-white / JPEG background noise to full transparency
            if a == 0 or (abs(r - bg_r) < 18 and abs(g - bg_g) < 18 and abs(b - bg_b) < 18):
                px[x, y] = (0, 0, 0, 0)

    # 3. Quantize to clean solid palette colors to wipe out JPEG compression artifacts
    rgb_temp = Image.new("RGB", (target_w, target_h), (115, 197, 164))
    mask = crisp.split()[3]
    rgb_temp.paste(crisp.convert("RGB"), mask=mask)

    indexed = rgb_temp.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    # Ensure index 0 is transparent
    pal = indexed.getpalette()
    key_idx = indexed.getpixel((0, 0))
    if key_idx != 0 and pal is not None:
        c0 = pal[0:3]
        ck = pal[key_idx * 3 : key_idx * 3 + 3]
        pal[0:3] = ck
        pal[key_idx * 3 : key_idx * 3 + 3] = c0
        indexed.putpalette(pal)

        q_px = indexed.load()
        for y in range(target_h):
            for x in range(target_w):
                if q_px[x, y] == key_idx:
                    q_px[x, y] = 0
                elif q_px[x, y] == 0:
                    q_px[x, y] = key_idx

    out_path.parent.mkdir(parents=True, exist_ok=True)
    indexed.save(out_path, format="PNG", transparency=0)
    print(f"Saved crisp 128x128 indexed PNG -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert blurry upscaled sprite sheets into crisp 128x128 PNGs.")
    parser.add_argument("inputs", nargs="+", type=Path, help="Input image file(s)")
    parser.add_argument("--out-dir", type=Path, default=Path("clean_sprites"), help="Output directory")
    parser.add_argument("--width", type=int, default=128, help="Native sheet width (default: 128)")
    parser.add_argument("--height", type=int, default=128, help="Native sheet height (default: 128)")
    parser.add_argument("--colors", type=int, default=16, help="Palette size (default: 16)")
    args = parser.parse_args()

    for src in args.inputs:
        out_file = args.out_dir / f"{src.stem}.png"
        clean_pixel_sheet(src, out_file, args.width, args.height, args.colors)
