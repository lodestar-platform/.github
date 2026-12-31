# AGENTS.md

## What this is

The Lodestar Platform organization's profile page, its icons, and the source of the naming convention and of the page
checker that other repositories copy. The repository is public; change it by pull request.

## Where to read

| Task | Read |
|---|---|
| what lies where | [README.md](README.md) |
| add or change an icon | [the brand icons skill](.claude/skills/lodestar-brand-icons/SKILL.md) |
| draw and check the icons | [brand/README.md](brand/README.md#regenerate-and-check) |
| a name, or how a page is written | [NAMING.md](NAMING.md) |
| a new version of the convention | [NAMING.md](NAMING.md#this-repository) |
| the organization's profile page | [profile/README.md](profile/README.md) |
| the weekly checks | [docs-links.yml](.github/workflows/docs-links.yml), [naming-drift.yml](.github/workflows/naming-drift.yml) |

## Commands

```bash
python3 -I tools/naming_copy.py check                       # NAMING.md: the shared part fits line 1
python3 -I tools/naming_copy.py check tools/naming_copy.py  # the script was sealed after its last change
python3 -I tools/naming_copy.py check tools/docs_check.py   # the same for the page checker
python3 -I tools/docs_check.py                              # the Markdown pages
python3 -m unittest discover -s tests                       # the tests of both scripts
uv run --script brand/tools/make_logos.py --check           # the SVGs are what the code draws (needs uv)
uv run --script brand/tools/check_logos.py                  # the exports against the brand rules (needs uv)

# how the pages are written (needs Docker)
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD:/workdir:ro" \
  davidanson/markdownlint-cli2@sha256:b08223e17462fa15145e5ec429cd965cda4f9bc006ead6cd4dacc7de1a4edb06 '**/*.md'

python3 -I tools/naming_copy.py drift NAMING.md             # are the public copies current? (needs the network)
```

The first `uv run` needs the network. Writing the PNGs needs the cairo library.

## Always

- **Seal a change of the shared part of `NAMING.md` or of a copied script** with a new version:
  `python3 -I tools/naming_copy.py seal X.Y.Z`, with the script's path after the version for a script. CI fails without
  it.
- **Merge a new version here first,** then open a pull request in each repository with a copy
  ([how](NAMING.md#this-repository)). `charts` does not copy the checker: its `Makefile` pins a commit and two sha256.
- **After a drawing change, export and run both brand checks,** and commit the function, the SVG and the PNGs together.
- **Look at `brand/review/family.png`** after a drawing change (by hand: meaning and distinctness).
- **Record a new icon** in the skill's family table and in `brand/README.md`.
- **Pin an action by its full commit.** The shared `Baseline` workflow alone is called by release tag
  (`.github/zizmor.yml`).

## Ask first

- A change to the parent mark or to an approved icon: the owner approves it.

## Never

- Edit an SVG in `brand/icons/` by hand: change `brand/tools/make_logos.py`.
- Loosen a threshold in `brand/tools/check_logos.py` to pass: change the drawing.
- Name a private repository on the profile page (by hand: nothing checks it).
- Put the template's icon into the template's tracked files: every copy of the template would carry the brand.
- Upload a profile picture or social preview: the owner does that.
- Put a secret or a private value into a file: the repository is public.
