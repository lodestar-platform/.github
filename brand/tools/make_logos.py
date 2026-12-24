#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["cairosvg==2.9.1"]
# [tool.uv]
# exclude-newer = "2026-11-29T00:00:00Z"
# ///
"""Draw the Lodestar Platform icon family as SVG masters and export its PNG sizes.

    uv run brand/tools/make_logos.py            write every icon into brand/icons/
    uv run brand/tools/make_logos.py --check    fail if a committed SVG differs from what this draws

Every icon is drawn here, from one palette on one 1024 canvas, so the family stays consistent and a
change to any icon is reviewable as code. The SVGs are the masters; the PNGs are exports of them.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable
from pathlib import Path

NAVY = "#0B1530"
GOLD = "#F2B84B"  # lit facets, the main mass
SHADOW = "#D99A2B"  # shaded facets
CYAN = "#5ED3E6"  # connections and supporting structures
SIZE = 1024
SOCIAL_W, SOCIAL_H, SOCIAL_MARK = 1280, 640, 560  # GitHub's social preview card, and the icon on it
PNG_SIZES = ((1024, ""), (512, "-512"), (256, "-256"))
ICONS_DIR = Path(__file__).resolve().parent.parent / "icons"

Point = tuple[float, float]


def icon_svg(mark: str) -> str:
    """A complete icon: the navy field, then the mark."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
        f'<rect width="{SIZE}" height="{SIZE}" fill="{NAVY}"/>{mark}</svg>\n'
    )


def social_svg(mark: str) -> str:
    """The mark centred on a navy social preview card."""
    scale = SOCIAL_MARK / SIZE
    x, y = (SOCIAL_W - SOCIAL_MARK) / 2, (SOCIAL_H - SOCIAL_MARK) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SOCIAL_W}" height="{SOCIAL_H}" '
        f'viewBox="0 0 {SOCIAL_W} {SOCIAL_H}"><rect width="{SOCIAL_W}" height="{SOCIAL_H}" fill="{NAVY}"/>'
        f'<g transform="translate({x:g},{y:g}) scale({scale:g})">{mark}</g></svg>\n'
    )


def poly(points: list[Point], fill: str) -> str:
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}"/>'


# The facet convention: light comes from the upper left, so a shape's upper or left facet is GOLD
# and its lower or right facet is SHADOW.


def lodestar_platform() -> str:
    """The parent mark: a faceted four-pointed star, its north ray a third longer, between field arcs."""
    cx, cy = 512.0, 531.5  # centred on the whole mark, arcs included
    north, ray, waist = 300.0, 225.0, 48.0
    n, e, s, w = (cx, cy - north), (cx + ray, cy), (cx, cy + ray), (cx - ray, cy)
    ne, se = (cx + waist, cy - waist), (cx + waist, cy + waist)
    sw, nw = (cx - waist, cy + waist), (cx - waist, cy - waist)
    c = (cx, cy)
    star = "".join([
        poly([n, nw, c], GOLD), poly([n, c, ne], SHADOW),
        poly([e, ne, c], GOLD), poly([e, c, se], SHADOW),
        poly([s, sw, c], GOLD), poly([s, c, se], SHADOW),
        poly([w, nw, c], GOLD), poly([w, c, sw], SHADOW),
    ])  # fmt: skip

    def field_arcs(top: float, bottom: float, end_x: float, outer_mid: float, thick: float, fill: str) -> str:
        """A tapered crescent on the left and its mirror on the right, like a magnet's field lines."""
        mid = (top + bottom) / 2
        q_out, q_in = 2 * outer_mid - end_x, 2 * (outer_mid + thick) - end_x  # quadratic control points

        def crescent(x0: float, qo: float, qi: float) -> str:
            return (
                f'<path d="M{x0:.1f},{top:.1f} Q{qo:.1f},{mid:.1f} {x0:.1f},{bottom:.1f} '
                f'Q{qi:.1f},{mid:.1f} {x0:.1f},{top:.1f}Z" fill="{fill}"/>'
            )

        return crescent(end_x, q_out, q_in) + crescent(SIZE - end_x, SIZE - q_out, SIZE - q_in)

    arcs = field_arcs(272, 792, 330, 170, 34, GOLD) + field_arcs(327, 737, 345, 232, 28, CYAN)
    return arcs + star


def infra() -> str:
    """The foundation, connected: three isometric gold cubes on a cyan triangle."""

    def cube(cx: float, cy: float, s: float) -> str:
        w = s * math.cos(math.radians(30))
        top = [(cx, cy - s), (cx + w, cy - s / 2), (cx, cy), (cx - w, cy - s / 2)]
        left = [(cx - w, cy - s / 2), (cx, cy), (cx, cy + s), (cx - w, cy + s / 2)]
        right = [(cx, cy), (cx + w, cy - s / 2), (cx + w, cy + s / 2), (cx, cy + s)]
        seams = (
            f'<polyline points="{cx - w:.1f},{cy - s / 2:.1f} {cx:.1f},{cy:.1f} {cx + w:.1f},{cy - s / 2:.1f}" '
            f'fill="none" stroke="{NAVY}" stroke-width="7"/>'
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy + s:.1f}" stroke="{NAVY}" stroke-width="7"/>'
        )
        return poly(left, GOLD) + poly(right, SHADOW) + poly(top, GOLD) + seams

    a, b, c = (512.0, 368.0), (310.0, 668.0), (714.0, 668.0)
    links = (
        f'<polygon points="{a[0]:g},{a[1]:g} {b[0]:g},{b[1]:g} {c[0]:g},{c[1]:g}" fill="none" '
        f'stroke="{CYAN}" stroke-width="26" stroke-linejoin="round"/>'
    )
    return links + cube(*a, 132) + cube(*b, 132) + cube(*c, 132)


def deploy() -> str:
    """A release landing where it runs: a faceted gold arrow rising through a cyan ring."""
    cx = 512.0
    tip, head_base, head_w, shaft_w, shaft_end = 196.0, 452.0, 205.0, 72.0, 822.0
    ring_y, rx, ry = 728.0, 285.0, 94.0

    def ring_half(sweep: int) -> str:
        return (
            f'<path d="M{cx - rx:g},{ring_y:g} A{rx:g},{ry:g} 0 0 {sweep} {cx + rx:g},{ring_y:g}" '
            f'fill="none" stroke="{CYAN}" stroke-width="28"/>'
        )

    arrow = poly(
        [(cx, tip), (cx - head_w, head_base), (cx - shaft_w, head_base), (cx - shaft_w, shaft_end), (cx, shaft_end)],
        GOLD,
    ) + poly(
        [(cx, tip), (cx, shaft_end), (cx + shaft_w, shaft_end), (cx + shaft_w, head_base), (cx + head_w, head_base)],
        SHADOW,
    )
    return ring_half(1) + arrow + ring_half(0)  # the ring's back half behind the arrow, its front half over it


def pipelines() -> str:
    """One path through ordered stages: an S-shaped gold path, cyan start and end, a faceted middle stage."""
    r1, r2, r3 = 282.0, 512.0, 742.0
    xl, xr, rad, node = 364.0, 660.0, 115.0, 150.0
    h = node / 2
    path = (
        f'<path d="M300,{r1:g} H{xr:g} A{rad:g},{rad:g} 0 0 1 {xr:g},{r2:g} H{xl:g} '
        f'A{rad:g},{rad:g} 0 0 0 {xl:g},{r3:g} H724" fill="none" stroke="{GOLD}" stroke-width="56"/>'
    )

    def stage(cx: float, cy: float) -> str:
        return f'<rect x="{cx - h:g}" y="{cy - h:g}" width="{node:g}" height="{node:g}" rx="30" fill="{CYAN}"/>'

    middle = (
        f'<defs><clipPath id="pipelines-stage"><rect x="{512 - h:g}" y="{r2 - h:g}" width="{node:g}" '
        f'height="{node:g}" rx="30"/></clipPath></defs>'
        f'<rect x="{512 - h - 12:g}" y="{r2 - h - 12:g}" width="{node + 24:g}" '
        f'height="{node + 24:g}" rx="40" fill="{NAVY}"/>'
        f'<g clip-path="url(#pipelines-stage)">'
        f"{poly([(512 - h, r2 - h), (512 + h, r2 - h), (512 - h, r2 + h)], GOLD)}"
        f"{poly([(512 + h, r2 - h), (512 + h, r2 + h), (512 - h, r2 + h)], SHADOW)}</g>"
    )
    return path + stage(250, r1) + stage(774, r3) + middle


def fullstack_template() -> str:
    """The tiers of a service: a faceted gold diamond over a gold and a cyan chevron."""
    cx, w, h, t, gap, top_y = 512.0, 300.0, 150.0, 62.0, 100.0, 382.0

    def chevron(k: int, left: str, right: str) -> str:
        y0 = top_y + k * gap  # follows the diamond's lower edges, k gaps lower
        return poly([(cx - w, y0), (cx, y0 + h), (cx, y0 + h + t), (cx - w, y0 + t)], left) + poly(
            [(cx, y0 + h), (cx + w, y0), (cx + w, y0 + t), (cx, y0 + h + t)], right
        )

    diamond = poly([(cx, top_y - h), (cx, top_y + h), (cx - w, top_y)], GOLD) + poly(
        [(cx, top_y - h), (cx + w, top_y), (cx, top_y + h)], SHADOW
    )
    return chevron(2, CYAN, CYAN) + chevron(1, GOLD, SHADOW) + diamond


# File name: the repository's name, lower case, hyphens. The parent mark comes first.
def charts() -> str:
    """The sea chart a project sails by: a folded chart of three faceted panels, a cyan course to its port."""
    xs, up, down, tall = (222.0, 415.3, 608.7, 802.0), 318.0, 392.0, 314.0
    tops = (down, up, down, up)
    panels = ""
    for i, fill in enumerate((GOLD, SHADOW, GOLD)):
        a, b = (xs[i], tops[i]), (xs[i + 1], tops[i + 1])
        panels += poly([a, b, (b[0], b[1] + tall), (a[0], a[1] + tall)], fill)
    course = "M302,592 C392,470 470,470 530,535 S650,590 712,470"
    route = "".join(
        f'<path d="{course}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" '
        f'stroke-linejoin="round"/><circle cx="712" cy="462" r="{radius}" fill="{colour}"/>'
        for colour, width, radius in ((NAVY, 70, 78), (CYAN, 34, 56))
    )
    return panels + route


ICONS: dict[str, Callable[[], str]] = {
    "lodestar-platform": lodestar_platform,
    "infra": infra,
    "deploy": deploy,
    "pipelines": pipelines,
    "fullstack-template": fullstack_template,
    "charts": charts,
}


def check(out: Path) -> list[str]:
    problems = []
    for name, draw in ICONS.items():
        path = out / f"{name}.svg"
        if not path.is_file():
            problems.append(f"{name}: no {path.name}; run without --check")
        elif path.read_text(encoding="utf-8") != icon_svg(draw()):
            problems.append(
                f"{name}: {path.name} differs from what make_logos.py draws; change the function, not the file"
            )
    problems += [
        f"{p.stem}: {p.name} has no drawing function in ICONS" for p in sorted(out.glob("*.svg")) if p.stem not in ICONS
    ]
    return problems


def export(out: Path) -> None:
    import cairosvg  # only exporting needs cairo

    out.mkdir(parents=True, exist_ok=True)
    for name, draw in ICONS.items():
        mark = draw()
        master = icon_svg(mark)
        (out / f"{name}.svg").write_text(master, encoding="utf-8")
        for size, suffix in PNG_SIZES:
            cairosvg.svg2png(
                bytestring=master.encode(),
                write_to=str(out / f"{name}{suffix}.png"),
                output_width=size,
                output_height=size,
            )
        cairosvg.svg2png(bytestring=social_svg(mark).encode(), write_to=str(out / f"{name}-social.png"))
        print(f"{name}: svg, png 1024/512/256, social 1280x640")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Draw the Lodestar icon family and export its PNGs.")
    parser.add_argument(
        "--check", action="store_true", help="compare the committed SVGs with the drawings; write nothing"
    )
    parser.add_argument("--out", type=Path, default=ICONS_DIR, help="the icons directory (default: brand/icons)")
    args = parser.parse_args(argv)
    if args.check:
        problems = check(args.out)
        for line in problems:
            print(line, file=sys.stderr)
        print("make_logos --check:", "FAILED" if problems else f"ok, {len(ICONS)} icons match their drawings")
        return 1 if problems else 0
    export(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
