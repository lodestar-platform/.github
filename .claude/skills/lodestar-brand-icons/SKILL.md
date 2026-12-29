---
name: lodestar-brand-icons
description: Use when a Lodestar Platform repository needs a logo, icon, avatar or social preview image, when an icon of the Lodestar family is added or changed, or when someone asks for the platform's colours, brand rules or where an icon file goes.
---

# Lodestar brand icons

The Lodestar Platform has one parent mark (the organization's) and one icon per repository. Every
icon is drawn as code in `brand/tools/make_logos.py`. The SVG it writes is the master, the PNGs are
exports, and `brand/tools/check_logos.py` enforces the rules a number can hold.

**Core principle:** an image model may sketch a concept, but the shipped icon is always redrawn as
a function in `make_logos.py`. Generated rasters drift in colour, padding and balance: the first
generated set missed the brand's navy, left the parent mark a 7 % margin, and let cyan rival gold.

## Palette

| Role | Hex | Use |
|---|---|---|
| Midnight navy | `#0B1530` | the whole background, and nothing else |
| Lodestar gold | `#F2B84B` | the main mass; lit facets |
| Shadow gold | `#D99A2B` | shaded facets |
| Signal cyan | `#5ED3E6` | connections, flow, supporting structures |

No other hue, no gradients, no glow, no texture, no text or letters.

## Family rules the checks cannot see

- **Gold leads, cyan supports.** The symbol's identity is gold; cyan links or carries it.
- **Faceted two-tone gold.** Light comes from the upper left: a shape's upper or left facet is
  `GOLD`, its lower or right facet `SHADOW`.
- **One metaphor, a few large shapes.** It must still read at 32 px: no thin lines, no small parts.
- **Its own silhouette.** Never the parent star, never a near-copy of a sibling. If two icons could
  be confused, change the metaphor, not the colours.
- **Approved icons stay as they are.** Fit a new icon to the family; changing the parent mark or an
  approved sibling needs the owner's approval.
- **The template stays generic.** `fullstack_template` gets its icon only as its GitHub social
  preview, never in its tracked files: every copy of the template would carry the brand.

## The family (check a new concept against it)

| File | Repository | Metaphor | Silhouette |
|---|---|---|---|
| `lodestar-platform` | the organization | a guiding star in a magnetic field | four-pointed faceted star, north ray a third longer, a gold and a cyan arc on each side |
| `infra` | infra | the foundation, connected | three isometric gold cubes on a cyan triangle |
| `deploy` | deploy | a release landing where it runs | faceted gold arrow rising through a cyan ring |
| `pipelines` | pipelines | one path through ordered stages | S-shaped gold path, cyan start and end stages, faceted gold middle stage |
| `fullstack-template` | fullstack_template | the tiers of a service | faceted gold diamond over a gold and a cyan chevron |
| `charts` | charts | the sea chart a project sails by | folded chart of three gold panels, a cyan course to its port |

Unused metaphors that fit the language: observability, a pulse line through radar arcs; security,
a faceted shield or key; networking, routed nodes; data, a vault of layered blocks; testing, a
calibration mark or a check inside a lens; messaging, routed signal waves.

## Adding or changing an icon

1. **Learn what the repository does** from its README and docs, not from its name. If it is still
   unclear, ask one question rather than invent a meaning.
2. **Pick one metaphor** and compare its silhouette with the family table.
3. **Optionally sketch** with an image model, using [references/concept-prompt.md](references/concept-prompt.md)
   and attaching `brand/icons/lodestar-platform.png` and the sibling icons. The sketch is a reference only.
4. **Draw it.** In `brand/tools/make_logos.py`, add `def <name>() -> str` that returns the mark's SVG
   elements on the 1024 canvas, using `poly`, the palette constants and the facet convention, and
   register it in `ICONS`. The name is the repository's, lower case, with hyphens. Fill facets as
   polygons; give every stroke `stroke-linejoin` and `stroke-linecap` (round, or miter for sharp
   corners), or its joins come out ragged.
5. **Export and check** from the repository root:

   ```
   uv run --script brand/tools/make_logos.py
   uv run --script brand/tools/make_logos.py --check
   uv run --script brand/tools/check_logos.py
   ```

   Every line must say `ok`. A failure names the rule; fix the drawing, never the threshold. The
   `ink` column is the visual weight: the share of the canvas the mark covers, which a repository
   icon keeps within its siblings' band.
6. **Look at it.** Open `brand/review/family.png`: each icon at 256 px, circle-cropped at 64 px as an
   avatar, and at 32 px. Ask: is it recognizable at 32 px, distinct from every sibling, no heavier or
   brighter than they are, and is the parent still the strongest mark? Iterate in code until yes.
7. **Record it.** Add a row to the family table above and the icon to the image row of
   `brand/README.md`. Then run `gh repo view lodestar-platform/<repository> --json visibility`: if it
   says `PUBLIC`, add a row to `profile/README.md` (the organization's public page names only public
   repositories); if the repository does not exist yet, say so in your report. Commit the function,
   the SVG and the PNGs together.
8. **Report** the repository, the metaphor, the files, and that the three commands ran clean. Uploads
   stay with the owner (GitHub has no API for them): `lodestar-platform.png` is the organization's
   profile picture, and `<name>-social.png` a repository's social preview (Settings, General, Social preview).

## Where each file goes

| Need | File |
|---|---|
| Organization profile picture | `lodestar-platform.png` (1024) |
| A repository's README | `<name>-256.png`, shown at width 112, linked from this repository's raw URL |
| Repository social preview | `<name>-social.png` (1280 x 640) |
| Favicon, docs site, anything scalable | `<name>.svg` |

## Common mistakes

| Mistake | Instead |
|---|---|
| Shipping the image model's PNG | Redraw it in `make_logos.py` |
| Editing an SVG in `brand/icons/` by hand | Change the function; `--check` fails on a hand edit |
| Loosening a threshold in `check_logos.py` to pass | Change the drawing |
| Thin strokes or small details | Fewer, larger shapes; check the 32 px row |
| Cyan as the main mass | Gold for the symbol, cyan for what connects it |
| A miniature parent star as a badge on a repository icon | The family shares a language, not a badge |

Last checked: 2026-12-29.
