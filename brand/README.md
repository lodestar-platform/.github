# Lodestar brand

The Lodestar Platform's icon family: one parent mark and one icon per repository, each drawn as code.

<p>
  <img src="icons/lodestar-platform-256.png" width="96" alt="Lodestar Platform">
  <img src="icons/infra-256.png" width="96" alt="infra">
  <img src="icons/deploy-256.png" width="96" alt="deploy">
  <img src="icons/pipelines-256.png" width="96" alt="pipelines">
  <img src="icons/fullstack-template-256.png" width="96" alt="fullstack_template">
  <img src="icons/charts-256.png" width="96" alt="charts">
</p>

## What is here

- `icons/<name>.svg`: the master of each icon.
- `icons/<name>.png` (1024 px), `<name>-512.png` and `<name>-256.png`: square exports.
- `icons/<name>-social.png`: a 1280 x 640 card for the repository's GitHub social preview.
- `tools/make_logos.py`: draws every icon and exports its PNGs. `--check` fails if a committed SVG
  differs from its drawing.
- `tools/check_logos.py`: checks the exports against the brand's measurable rules (background,
  padding, circular-crop safety, centring, palette, gold leading, visual weight) and draws `review/family.png`, a
  sheet of every icon at 256, 64 and 32 px. The sheet is not committed.

The palette, the family's rules, and where each file is used are in the
[brand icons skill](../.claude/skills/lodestar-brand-icons/SKILL.md). Claude Code loads that skill
on its own in this repository; people can read it as a guide.

## Regenerate and check

From the repository root, with [uv](https://docs.astral.sh/uv/) (each tool's dependencies are
pinned in the script and locked in the `.lock` file beside it):

```
uv run --script brand/tools/make_logos.py
uv run --script brand/tools/make_logos.py --check
uv run --script brand/tools/check_logos.py
```

Exporting needs the cairo library (`libcairo2` on Debian and Ubuntu).

## License

The drawings and the tools are under the [Apache License 2.0](../LICENSE). As its section 6 says,
the license grants no rights to the Lodestar name or marks.

<!-- trial of the code scanning rule -->
