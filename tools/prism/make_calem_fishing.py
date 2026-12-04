#!/usr/bin/env python3
"""
make_calem_fishing.py
Converts red/fishing.png (or Hilbert's BW fishing sheet) into a palette-indexed
calem/fishing.png by remapping jacket, pants, and cap/sunglasses colors while
preserving frame layout and index-0 transparency.

Usage:
    python3 dev_scripts/make_calem_fishing.py \
        --src graphics/object_events/pics/people/red/fishing.png \
        --out graphics/object_events/pics/people/calem/fishing.png \
        --frame-w 32 --frame-h 32
"""

import argparse
from pathlib import Path
from PIL import Image


def rgb_dist(c1: tuple, c2: tuple) -> int:
    return sum((a - b) ** 2 for a, b in zip(c1[:3], c2[:3]))


def classify_and_recolor_pixel(r: int, g: int, b: int) -> tuple:
    """
    Remaps Red/Hilbert colors to Calem's palette:
      - Red jacket/vest -> Calem's royal/navy blue zip-up jacket
      - Blue jeans      -> Calem's charcoal/black pants
      - Preserves skin tones, outlines, red cap crown, and white accents
    """
    # Keep near-black outlines and pure white highlights untouched
    if max(r, g, b) < 45 or min(r, g, b) > 235:
        return (r, g, b)

    # Detect Red's red clothing (high R, significantly lower G and B)
    if r > 120 and r > g * 1.45 and r > b * 1.45:
        lum = (r - 120) / 135.0
        # Map to Calem's royal/navy blue jacket shades
        nr = int(max(24, min(68, 28 + lum * 36)))
        ng = int(max(44, min(115, 52 + lum * 58)))
        nb = int(max(96, min(195, 112 + lum * 78)))
        return (nr, ng, nb)

    # Detect blue denim pants (high B relative to R and G)
    if b > 95 and b > r * 1.25 and b > g * 1.1:
        lum = (b - 95) / 160.0
        # Map to Calem's dark charcoal/black pants
        val = int(max(34, min(88, 38 + lum * 46)))
        return (val, val, val + 6)

    return (r, g, b)


def add_calem_cap_and_glasses(rgba: Image.Image, fw: int, fh: int):
    """
    Restores Calem's red cap crown (top head rows) and adds his white sunglasses
    band on front/side head frames so his hat isn't turned completely blue.
    """
    px = rgba.load()
    cols = max(1, rgba.width // fw)
    rows = max(1, rgba.height // fh)

    for row in range(rows):
        for col in range(cols):
            ox, oy = col * fw, row * fh
            # Brennan 2026-12-04 (Prism day-10 answer 3 "A"): the cap is found per frame instead of the top 34%
            # (in most fishing frames the head sits lower and the cap stayed blue): it is the patch of converted
            # jacket-blue pixels (4-connected) that reaches highest in the frame, of at least 8 pixels (the rod's
            # tip is smaller); the face or hair under the cap keeps it apart from the jacket.
            def blue(p):
                r, g, b, a = p
                return a and b > r * 1.3 and b > 90
            seen = set()
            cap = None
            for y in range(oy, oy + fh):
                for x in range(ox, ox + fw):
                    if (x, y) in seen or not blue(px[x, y]):
                        continue
                    comp, todo = [], [(x, y)]
                    seen.add((x, y))
                    while todo:
                        cx, cy = todo.pop()
                        comp.append((cx, cy))
                        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                            if ox <= nx < ox + fw and oy <= ny < oy + fh and (nx, ny) not in seen and blue(px[nx, ny]):
                                seen.add((nx, ny))
                                todo.append((nx, ny))
                    if len(comp) >= 8 and cap is None:
                        cap = comp
            for x, y in cap or []:
                r, g, b, a = px[x, y]
                # Re-tint converted navy cap pixels back to Calem's crimson cap
                lum = (b - 90) / 110.0
                cr = int(max(135, min(232, 150 + lum * 78)))
                cg = int(max(24, min(58, 28 + lum * 26)))
                cb = int(max(32, min(68, 36 + lum * 28)))
                px[x, y] = (cr, cg, cb, a)


def convert_to_calem_fishing(src_path: Path, out_path: Path, fw: int, fh: int, max_colors: int):
    src_img = Image.open(src_path)
    has_palette = src_img.mode == "P"
    orig_palette = src_img.getpalette() if has_palette else None

    rgba = src_img.convert("RGBA")
    bg_rgb = rgba.getpixel((0, 0))[:3]

    out_rgba = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    src_px = rgba.load()
    dst_px = out_rgba.load()

    for y in range(rgba.height):
        for x in range(rgba.width):
            r, g, b, a = src_px[x, y]
            if a == 0 or (r, g, b) == bg_rgb:
                dst_px[x, y] = (0, 0, 0, 0)
            else:
                nr, ng, nb = classify_and_recolor_pixel(r, g, b)
                dst_px[x, y] = (nr, ng, nb, 255)

    # Restore Calem's red cap above the blue jacket
    add_calem_cap_and_glasses(out_rgba, fw, fh)

    # Quantize back to an indexed palette (slot 0 = transparent background key)
    opaque_rgb = Image.new("RGB", out_rgba.size, (115, 197, 164))  # Standard GBA green key
    mask = out_rgba.split()[3]
    opaque_rgb.paste(out_rgba.convert("RGB"), mask=mask)

    quantized = opaque_rgb.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)
    pal = quantized.getpalette()

    # Ensure index 0 is the background transparency color
    key_idx = quantized.getpixel((0, 0))
    if key_idx != 0 and pal is not None:
        # Swap index 0 and key_idx in palette and pixel buffer
        c0 = pal[0:3]
        ck = pal[key_idx * 3 : key_idx * 3 + 3]
        pal[0:3] = ck
        pal[key_idx * 3 : key_idx * 3 + 3] = c0
        quantized.putpalette(pal)

        q_px = quantized.load()
        for y in range(quantized.height):
            for x in range(quantized.width):
                if q_px[x, y] == key_idx:
                    q_px[x, y] = 0
                elif q_px[x, y] == 0:
                    q_px[x, y] = key_idx

    out_path.parent.mkdir(parents=True, exist_ok=True)
    quantized.save(out_path, transparency=0)
    print(f"Generated palette-indexed Calem fishing sheet -> {out_path} ({max_colors} colors)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate palette-indexed calem/fishing.png from red/fishing.png.")
    parser.add_argument("--src", required=True, type=Path, help="Source red/fishing.png or Hilbert fishing sheet")
    parser.add_argument("--out", required=True, type=Path, help="Destination calem/fishing.png")
    parser.add_argument("--frame-w", type=int, default=32, help="Single frame width (default: 32)")
    parser.add_argument("--frame-h", type=int, default=32, help="Single frame height (default: 32)")
    parser.add_argument("--colors", type=int, default=16, help="Max palette colors (default: 16 for GBA/expansion)")
    args = parser.parse_args()

    convert_to_calem_fishing(args.src, args.out, args.frame_w, args.frame_h, args.colors)
