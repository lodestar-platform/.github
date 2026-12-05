#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# [tool.uv]
# exclude-newer = "2026-11-29T00:00:00Z"
# ///
"""Check the exported Lodestar icons against the brand's measurable rules, and draw the review sheet.

    uv run brand/tools/check_logos.py           check brand/icons, write brand/review/family.png

The rules a number can hold are checked here. The rest (meaning, distinctness, visual weight) is a
person's or an agent's judgement, made by looking at the review sheet at full, avatar and 32 px size.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

NAVY = (0x0B, 0x15, 0x30)
GOLDS = ((0xF2, 0xB8, 0x4B), (0xD9, 0x9A, 0x2B))
CYAN = (0x5E, 0xD3, 0xE6)
PARENT = "lodestar-platform"
BRAND = Path(__file__).resolve().parent.parent

SIZES = {"": (1024, 1024), "-512": (512, 512), "-256": (256, 256), "-social": (1280, 640)}
MIN_PADDING = 0.12  # of the canvas, on every side
LONGEST_SIDE = (0.50, 0.72)  # the mark's longest side, as a share of the canvas; the family spans 58-67 %
SAFE_RADIUS = 0.46  # every mark pixel inside this circle, so a circular avatar crop keeps it all
MAX_OFF_CENTRE = 0.03
MIN_PALETTE = 0.95  # share of mark pixels in the palette; the rest is anti-aliasing at the edges
MIN_GOLD = 0.50  # gold leads
INK = (0.11, 0.19)  # share of the canvas a repository icon's mark covers; the family spans 13-16 %


def dist(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    return math.dist(a[:3], b[:3])


def measure(path: Path) -> dict[str, float] | None:
    """The mark's geometry and colour shares, sampled every 2 px; None if the canvas is empty."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    xs, ys = [], []
    gold = cyan = in_palette = outside = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            p = px[x, y]
            if dist(p, NAVY) <= 40:
                continue
            xs.append(x)
            ys.append(y)
            nearest = min((*GOLDS, CYAN, NAVY), key=lambda c: dist(p, c))
            if dist(p, nearest) < 60:
                in_palette += 1
                gold += nearest in GOLDS
                cyan += nearest == CYAN
            if math.hypot(x - w / 2, y - h / 2) > SAFE_RADIUS * w:
                outside += 1
    if not xs:
        return None
    n = len(xs)
    return {
        "corners_navy": all(px[x, y] == NAVY for x in (0, w - 1) for y in (0, h - 1)),
        "padding": min(min(xs), min(ys), w - 1 - max(xs), h - 1 - max(ys)) / w,
        "longest": max(max(xs) - min(xs), max(ys) - min(ys)) / w,
        "off_centre": max(abs((min(xs) + max(xs)) / 2 - w / 2), abs((min(ys) + max(ys)) / 2 - h / 2)) / w,
        "outside_circle": outside,
        "ink": n / (len(range(0, w, 2)) * len(range(0, h, 2))),
        "palette": in_palette / n,
        "gold": gold / n,
        "cyan": cyan / n,
    }


def check_icon(icons: Path, name: str) -> list[str]:
    problems = []
    for suffix, size in SIZES.items():
        path = icons / f"{name}{suffix}.png"
        if not path.is_file():
            problems.append(f"missing {path.name}")
        elif Image.open(path).size != size:
            problems.append(f"{path.name} is {Image.open(path).size}, not {size}")
    if problems:
        return problems
    m = measure(icons / f"{name}.png")
    if m is None:
        return [f"{name}.png has no mark on it"]
    rules = [
        (m["corners_navy"], "the background is not exactly #0B1530"),
        (m["padding"] >= MIN_PADDING, f"padding {m['padding']:.1%} < {MIN_PADDING:.0%}"),
        (
            LONGEST_SIDE[0] <= m["longest"] <= LONGEST_SIDE[1],
            f"the mark spans {m['longest']:.0%}, not {LONGEST_SIDE[0]:.0%}-{LONGEST_SIDE[1]:.0%}",
        ),
        (m["outside_circle"] == 0, "part of the mark falls outside a circular avatar crop"),
        (m["off_centre"] <= MAX_OFF_CENTRE, f"the mark is {m['off_centre']:.1%} off centre"),
        (m["palette"] >= MIN_PALETTE, f"only {m['palette']:.0%} of the mark is in the palette"),
        (m["gold"] >= MIN_GOLD and m["gold"] > m["cyan"], f"gold {m['gold']:.0%} does not lead (cyan {m['cyan']:.0%})"),
        (
            name == PARENT or INK[0] <= m["ink"] <= INK[1],
            f"the mark covers {m['ink']:.1%} of the canvas; a sibling's weight is {INK[0]:.0%}-{INK[1]:.0%}",
        ),
    ]
    problems += [message for ok, message in rules if not ok]
    social = Image.open(icons / f"{name}-social.png").convert("RGB")
    if social.getpixel((0, 0)) != NAVY:
        problems.append(f"{name}-social.png: the background is not exactly #0B1530")
    print(
        f"{name:20} span {m['longest']:4.0%}  padding {m['padding']:5.1%}  ink {m['ink']:5.1%}  gold {m['gold']:4.0%}  "
        f"cyan {m['cyan']:4.0%}  palette {m['palette']:4.0%}  {'ok' if not problems else 'FAILED'}"
    )
    return problems


def review_sheet(icons: Path, names: list[str], out: Path) -> None:
    """Every icon at 256 px, circle-cropped at 64 px (an avatar) and at 32 px, side by side."""
    tile, gap = 256, 24
    sheet = Image.new("RGB", (len(names) * (tile + gap) + gap, tile + 150), "white")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        master = Image.open(icons / f"{name}.png").convert("RGB")
        x = gap + i * (tile + gap)
        draw.text((x, 6), name, fill="black")
        sheet.paste(master.resize((tile, tile), Image.LANCZOS), (x, 24))
        mask = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 63, 63), fill=255)
        sheet.paste(master.resize((64, 64), Image.LANCZOS), (x, tile + 40), mask)
        sheet.paste(master.resize((32, 32), Image.LANCZOS), (x + 88, tile + 56))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the Lodestar icons and draw the review sheet.")
    parser.add_argument("--icons", type=Path, default=BRAND / "icons")
    parser.add_argument("--sheet", type=Path, default=BRAND / "review" / "family.png")
    args = parser.parse_args(argv)
    names = sorted((p.stem for p in args.icons.glob("*.svg")), key=lambda n: (n != PARENT, n))
    if not names:
        print(f"no icons in {args.icons}", file=sys.stderr)
        return 1
    failed = {name: problems for name in names if (problems := check_icon(args.icons, name))}
    for name, problems in failed.items():
        for problem in problems:
            print(f"  {name}: {problem}", file=sys.stderr)
    review_sheet(args.icons, names, args.sheet)
    print(f"review sheet: {args.sheet}")
    print("check_logos:", f"FAILED ({len(failed)} of {len(names)})" if failed else f"ok, {len(names)} icons")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
