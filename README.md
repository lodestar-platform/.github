<img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/lodestar-platform-256.png" alt="" width="112" align="right">

# .github

The Lodestar Platform organization's profile and brand.

- [`profile/README.md`](profile/README.md): the page on the organization's GitHub profile.
- [`brand/`](brand/README.md): the icon family, its SVG masters and PNG exports, and the tools that
  draw and check them.
- [`NAMING.md`](NAMING.md): how the organization's repositories name things and write their pages. Most other
  repositories hold a copy, and [`tools/naming_copy.py`](tools/naming_copy.py) seals and compares the copies. [`tools/docs_check.py`](tools/docs_check.py) checks the Markdown pages of a repository.
- [`.claude/skills/lodestar-brand-icons/`](.claude/skills/lodestar-brand-icons/SKILL.md): how to add
  or change an icon, for people and coding agents.
- [`AGENTS.md`](AGENTS.md): the commands and rules for coding agents.

This repository holds no community health files (such as `SECURITY.md` or issue templates), so it
sets no defaults for the organization's other repositories.

On each pull request the CI checks the icons, and the job `Baseline` adds the checks that every repository of the
organization shares: secrets, workflows and new dependencies. They come from
[`pipelines`](https://github.com/lodestar-platform/pipelines) at a released version.
