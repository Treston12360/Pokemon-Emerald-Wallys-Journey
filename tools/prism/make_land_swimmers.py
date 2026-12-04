#!/usr/bin/env python3
"""
make_land_swimmers.py
Generates full 4x4 (16-frame) on-land walking overworld sheets for BW Male and
Female Swimmers by compositing the water Swimmer's head (cap + goggles) onto
a 4x4 BW walking body and recoloring the outfit into swim trunks / swimsuit.

Usage:
    python3 dev_scripts/make_land_swimmers.py \
        --water-swimmer path/to/bw_water_swimmer.png \
        --walk-base path/to/bw_walk_body_4x4.png \
        --out graphics/object_events/pics/people/swimmer_m_land.png \
        --gender male \
        --frame-w 32 --frame-h 32
"""

import argparse
from pathlib import Path
from PIL import Image


def extract_swimmer_colors(water_img: Image.Image, fw: int, fh: int):
    """
    Samples the primary swimsuit/cap accent color and skin tone from the
    water Swimmer's down-facing frame (Row 0, Col 0).
    """
    frame = water_img.crop((0, 0, fw, fh)).convert("RGBA")
    bg = frame.getpixel((0, 0))[:3]

    swimsuit_candidates = []
    skin_candidates = []

    for r, g, b, a in frame.getdata():
        if a == 0 or (r, g, b) == bg or max(r, g, b) < 55:
            continue
        # Saturated blues, pinks, or reds -> swimsuit/cap colors
        if (b > r * 1.25 and b > 100) or (r > b * 1.25 and r > 130 and g < 110):
            swimsuit_candidates.append((r, g, b))
        # Warm peach/tan tones -> skin tone
        elif r > g > b and r > 150 and (r - b) > 35:
            skin_candidates.append((r, g, b))

    swimsuit_candidates.sort(key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])
    skin_candidates.sort(key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])

    return swimsuit_candidates, skin_candidates


def recolor_body_to_swimwear(body_frame: Image.Image, swimsuit_cols: list, skin_cols: list, gender: str, bg_rgb: tuple) -> Image.Image:
    """
    Recolors the walking body base into bare skin + swim trunks (male) or
    swimsuit (female) while keeping outlines intact.
    """
    rgba = body_frame.convert("RGBA")
    out = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    src_px = rgba.load()
    dst_px = out.load()

    mid_skin = skin_cols[len(skin_cols) // 2] if skin_cols else (232, 184, 144)
    dark_skin = skin_cols[0] if skin_cols else (192, 144, 104)
    mid_suit = swimsuit_cols[len(swimsuit_cols) // 2] if swimsuit_cols else ((40, 128, 224) if gender == "male" else (224, 72, 120))
    dark_suit = swimsuit_cols[0] if swimsuit_cols else ((24, 80, 168) if gender == "male" else (168, 40, 88))

    w, h = rgba.size
    torso_top = int(h * 0.44)
    waist_y = int(h * 0.66)
    trunks_bottom = int(h * 0.80)

    for y in range(h):
        for x in range(w):
            r, g, b, a = src_px[x, y]
            if a == 0 or (r, g, b) == bg_rgb:
                dst_px[x, y] = (0, 0, 0, 0)
                continue

            # Preserve near-black pixel outlines
            if max(r, g, b) < 55:
                dst_px[x, y] = (r, g, b, 255)
                continue

            lum = 0.299 * r + 0.587 * g + 0.114 * b

            if gender == "male":
                # Upper torso -> bare chest/shoulders; waist-to-thigh -> swim trunks; lower legs -> bare legs
                if waist_y <= y <= trunks_bottom:
                    dst_px[x, y] = (*(mid_suit if lum > 110 else dark_suit), 255)
                elif y >= torso_top:
                    dst_px[x, y] = (*(mid_skin if lum > 115 else dark_skin), 255)
                else:
                    dst_px[x, y] = (r, g, b, 255)
            else:
                # Female: swimsuit across torso/hips, bare arms and lower legs
                is_center_torso = (w * 0.30) <= x <= (w * 0.70)
                if torso_top <= y <= trunks_bottom and is_center_torso:
                    dst_px[x, y] = (*(mid_suit if lum > 110 else dark_suit), 255)
                elif y >= torso_top:
                    dst_px[x, y] = (*(mid_skin if lum > 115 else dark_skin), 255)
                else:
                    dst_px[x, y] = (r, g, b, 255)

    return out


def build_land_swimmer(water_path: Path, base_path: Path, out_path: Path, gender: str, fw: int, fh: int, max_colors: int):
    water_img = Image.open(water_path).convert("RGBA")
    base_img = Image.open(base_path).convert("RGBA")

    water_bg = water_img.getpixel((0, 0))[:3]
    base_bg = base_img.getpixel((0, 0))[:3]

    swimsuit_cols, skin_cols = extract_swimmer_colors(water_img, fw, fh)
    out_sheet = Image.new("RGBA", (fw * 4, fh * 4), (0, 0, 0, 0))

    # Head crop covers cap/hair, goggles, and face (top 48% of frame)
    head_h = int(fh * 0.48)

    for row in range(4):
        # Water Swimmer sheets usually have 1 or 2 frames per direction in Column 0 (or Cols 0-1)
        head_src_box = (0, row * fh, fw, row * fh + head_h)
        if water_img.height >= (row + 1) * fh and water_img.width >= fw:
            head_crop = water_img.crop(head_src_box)
        else:
            head_crop = water_img.crop((0, 0, fw, head_h))

        # Strip background key from head crop
        h_px = head_crop.load()
        for hy in range(head_crop.height):
            for hx in range(head_crop.width):
                r, g, b, a = h_px[hx, hy]
                if a == 0 or (r, g, b) == water_bg:
                    h_px[hx, hy] = (0, 0, 0, 0)

        for col in range(4):
            body_box = (col * fw, row * fh, (col + 1) * fw, (row + 1) * fh)
            body_frame = base_img.crop(body_box)
            swimmer_body = recolor_body_to_swimwear(body_frame, swimsuit_cols, skin_cols, gender, base_bg)

            # Apply 1px vertical step bob on walking frames (cols 1 and 3)
            bob_y = 1 if col in (1, 3) else 0
            swimmer_body.paste(head_crop, (0, bob_y), head_crop)
            out_sheet.paste(swimmer_body, (col * fw, row * fh))

    # Quantize to 16-color indexed PNG with slot 0 as transparent key
    rgb_temp = Image.new("RGB", out_sheet.size, (115, 197, 164))
    mask = out_sheet.split()[3]
    rgb_temp.paste(out_sheet.convert("RGB"), mask=mask)

    indexed = rgb_temp.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = indexed.getpalette()
    key_idx = indexed.getpixel((0, 0))
    if key_idx != 0 and pal is not None:
        c0 = pal[0:3]
        ck = pal[key_idx * 3 : key_idx * 3 + 3]
        pal[0:3] = ck
        pal[key_idx * 3 : key_idx * 3 + 3] = c0
        indexed.putpalette(pal)

        q_px = indexed.load()
        for y in range(indexed.height):
            for x in range(indexed.width):
                if q_px[x, y] == key_idx:
                    q_px[x, y] = 0
                elif q_px[x, y] == 0:
                    q_px[x, y] = key_idx

    out_path.parent.mkdir(parents=True, exist_ok=True)
    indexed.save(out_path, format="PNG", transparency=0)
    print(f"Generated 4x4 on-land {gender} swimmer sheet -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Splice BW water Swimmer heads onto a 4x4 walking body.")
    parser.add_argument("--water-swimmer", required=True, type=Path, help="Cropped BW water Swimmer sheet (4 rows x 1-2 cols)")
    parser.add_argument("--walk-base", required=True, type=Path, help="Complete 4x4 BW walking body sheet (e.g. Black Belt or Beauty)")
    parser.add_argument("--out", required=True, type=Path, help="Output indexed PNG path")
    parser.add_argument("--gender", choices=["male", "female"], required=True, help="Swimmer gender (male or female)")
    parser.add_argument("--frame-w", type=int, default=32, help="Frame width (default: 32)")
    parser.add_argument("--frame-h", type=int, default=32, help="Frame height (default: 32)")
    parser.add_argument("--colors", type=int, default=16, help="Max indexed colors (default: 16)")
    args = parser.parse_args()

    build_land_swimmer(args.water_swimmer, args.walk_base, args.out, args.gender, args.frame_w, args.frame_h, args.colors)
