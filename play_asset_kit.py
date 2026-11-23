#!/usr/bin/env python3
"""
play_asset_kit.py — PlayAssetKit (SudarshanTechLabs)

Generates Google Play Store listing assets from one source image:
  hi-res icon   512 x 512  (icon-512.png)
  feature graphic 1024 x 500 (feature-1024x500.png) — source centred on a background
Requires Pillow.

Usage:
  python3 play_asset_kit.py <source_image> [--out DIR] [--bg "#101014"]
  python3 play_asset_kit.py --about
"""
import sys
import argparse
from pathlib import Path

ABOUT = ("\n  PlayAssetKit v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def hex_rgb(s: str):
    s = s.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or any(c not in "0123456789abcdefABCDEF" for c in s):
        raise ValueError(f"expected #RGB or #RRGGBB, got {s!r}")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def fit_size(w: int, h: int, box_w: int, box_h: int):
    """Scale (w, h) to fit inside box_w x box_h, keeping the aspect ratio."""
    scale = min(box_w / w, box_h / h)
    return max(1, int(w * scale)), max(1, int(h * scale))


def main():
    if "--about" in sys.argv:
        print(ABOUT)
        return
    ap = argparse.ArgumentParser(description="PlayAssetKit — Play listing assets from one image")
    ap.add_argument("source")
    ap.add_argument("--out", default=None)
    ap.add_argument("--bg", default="#101014")
    a = ap.parse_args()

    try:
        from PIL import Image
    except ImportError:
        print("Pillow required:  python3 -m pip install --user Pillow")
        sys.exit(1)

    src = Path(a.source)
    if not src.is_file():
        print(f"not a file: {src}")
        sys.exit(1)
    try:
        bg = hex_rgb(a.bg)
    except ValueError as e:
        ap.error(f"--bg: {e}")
    out = Path(a.out) if a.out else src.parent / "play-assets"
    out.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as im:
        im = im.convert("RGBA")
        if max(im.size) < 512:
            print(f"  ! source is {im.width}x{im.height}; icon will be padded, feature graphic upscaled",
                  file=sys.stderr)

        # hi-res icon 512x512 (contain, transparent padding preserved via RGBA→flatten on bg)
        icon = im.copy()
        icon.thumbnail((512, 512), Image.LANCZOS)
        canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        canvas.paste(icon, ((512 - icon.width) // 2, (512 - icon.height) // 2), icon)
        canvas.save(out / "icon-512.png")

        # feature graphic 1024x500 — source fit within 85% width / 70% height, centred on bg
        fw, fh = 1024, 500
        feat = Image.new("RGB", (fw, fh), bg)
        logo = im.copy()
        logo = logo.resize(fit_size(logo.width, logo.height, int(fw * 0.85), int(fh * 0.7)), Image.LANCZOS)
        feat.paste(logo, ((fw - logo.width) // 2, (fh - logo.height) // 2), logo)
        feat.save(out / "feature-1024x500.png")

    print(f"  ✓ wrote to {out}/")
    print("    icon-512.png            512x512")
    print("    feature-1024x500.png    1024x500")


if __name__ == "__main__":
    main()
