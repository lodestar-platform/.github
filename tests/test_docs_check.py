"""tools/docs_check.py on small throwaway repositories. Run: python3 -m unittest discover -s tests"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("docs_check", ROOT / "tools" / "docs_check.py")
docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(docs)

ALL = list(docs.RULES)
HEAD = "- **When:** now\n- **Before you start:** nothing\n- **How long:** not measured\n- **Who:** you\n"
MAIN = "# Runbooks\n\n[setup](setup/README.md) [make one](setup/one.md) [drills](drills.md)\n"
OPS = {
    "docs/operations/README.md": MAIN,
    "docs/operations/setup/README.md": "# Setup\n\n[one](one.md)\n",
    "docs/operations/setup/one.md": "# One\n\n" + HEAD,
    "docs/operations/drills.md": "# Drills\n",
}


class Repo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def put(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text if isinstance(text, bytes) else text.encode())
        subprocess.run(["git", "-C", str(self.root), "add", "-A"], check=True)

    def settings(self, rules=ALL, **more):
        self.put({"tools/docs-check.json": json.dumps({"rules": rules, "reference": ["drills.md"], **more})})

    def run_it(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = docs.main(["--root", str(self.root), *args])
        return code, out.getvalue() + err.getvalue()

    def found(self, rule, files, **settings):
        self.put(files)
        self.settings([rule], **settings)
        code, text = self.run_it()
        self.assertEqual(code, 1, text)
        self.assertIn(f" {rule} ", text)
        return text

    def clean(self, rule, files, **settings):
        self.put(files)
        self.settings([rule], **settings)
        code, text = self.run_it()
        self.assertEqual(code, 0, text)
        return text


class Links(Repo):
    def test_a_missing_and_an_untracked_target_are_found(self):
        (self.root / "new.md").write_text("# N\n")
        self.put({".gitignore": "new.md\n"})
        text = self.found("links", {"a.md": "[x](gone.md)\n\n[y](new.md)\n\n![z](../out.png)\n\n[r]: nowhere\n"})
        for line, target in ((1, "gone.md"), (3, "new.md"), (5, "out.png"), (7, "nowhere")):
            self.assertRegex(text, rf"a\.md:{line} links .*{target}")

    def test_right_links_and_links_in_code_pass(self):
        self.clean(
            "links",
            {
                "d/a b.md": "# B\n",
                "a.md": "[x](d/a%20b.md) [y](<d/a b.md>) [d](d/) [root](/d) <img src='d/a b.md'>\n"
                "[web](https://x.test/y)\n"
                "`[no](gone.md)` <!-- [no](gone.md) --> [badge](../../actions)\n\n```\n[no](gone.md)\n```\n\n"
                "text\n\n    [no](gone.md)\n\n- item\n\n      ```sh\n      [no](gone.md)\n      ```\n",
            },
        )

    def test_a_link_in_a_wrapped_line_of_a_list_is_read(self):
        self.found("links", {"a.md": "- item\n\n    more [x](gone.md)\n"})

    def test_a_symbolic_link_out_of_the_repository_is_found(self):
        (self.root.parent / "secret").write_text("x")
        os.symlink("../secret", self.root / "away")
        self.found("links", {"a.md": "[x](away)\n"})

    def test_a_page_that_is_a_link_out_of_the_repository_cannot_be_read(self):
        (self.root.parent / "secret.md").write_text("# S\n")
        os.symlink("../secret.md", self.root / "a.md")
        self.put({})
        self.assertEqual(self.run_it()[0], 2)


class Anchors(Repo):
    PAGE = (
        "# Über `make up_all` now?\n\n## A [link](b.md) here\n\n## Twice\n\n## Twice\n\n"
        "Setext *title*\n---\n\n<a id='Own'></a>\n\n## _so_ & a -- b\n\n```\n## In code\n```\n"
    )

    def test_github_anchors_are_known(self):
        names = ["über-make-up_all-now", "a-link-here", "twice", "twice-1", "setext-title", "Own", "so--a----b"]
        self.clean("anchors", {"b.md": self.PAGE, "a.md": "".join(f"[x](b.md#{n})\n" for n in names)})

    def test_a_wrong_anchor_is_found(self):
        for name in ("twice-2", "in-code", "uber-make-up_all-now"):
            self.found("anchors", {"b.md": self.PAGE, "a.md": f"[x](b.md#{name})\n"})


class Formats(Repo):
    def test_a_line_link_is_found(self):
        url = "https://github.com/lodestar-platform/infra/blob/main/Makefile#L4"
        self.assertIn("a.md:1", self.found("line-links", {"a.md": f"See {url}.\n"}))
        self.found("line-links", {"a.md": "[x](b.sh#L4-L9)\n", "b.sh": ""})

    def test_other_links_pass(self):
        self.clean("line-links", {"a.md": "https://github.com/other/x/blob/v1/a#L4 `b.sh#L1` [y](#list)\n"})

    def test_titles(self):
        for text in ("## No first\n", "# One\n\n# Two\n", "# One\n\n### Three\n", "text only\n"):
            self.found("titles", {"a.md": text})

    def test_right_titles_pass(self):
        self.clean("titles", {"a.md": "---\nx: 1\n---\n<h1>One</h1>\n\n## Two\n\n### Three\n\n## Two again\n"})


class Operations(Repo):
    def test_a_right_tree_passes(self):
        for rule in ("index", "head", "places"):
            self.clean(rule, OPS)

    def test_index(self):
        base = "docs/operations/"
        for files in (
            {base + "README.md": "# R\n"},
            {base + "setup/README.md": "# Setup\n"},
            {base + "setup/two.md": "# Two\n\n" + HEAD},
        ):
            self.put(OPS)
            self.found("index", files)

    def test_a_folder_without_an_index_is_found(self):
        self.put(OPS)
        self.found("index", {"docs/operations/operate/x.md": "# X\n\n" + HEAD})

    def test_places(self):
        base = "docs/operations/"
        for name, text in (
            ("howto/x.md", "# X\n"),
            ("notes.md", "# N\n"),
            ("setup/README.md", "# Installing\n"),
            ("setup/deep/x.md", "# X\n"),
            ("drills.md", "# D\n" + "x\n" * 800),
        ):
            self.put(OPS)
            self.found("places", {base + name: text})

    def test_head(self):
        page = "docs/operations/setup/one.md"
        for text in ("# One\n\nWords first.\n\n" + HEAD, "# One\n\n" + HEAD.replace("- **Who:** you\n", ""), "# One\n"):
            self.put(OPS)
            self.found("head", {page: text})
        self.put(OPS)
        self.clean("head", {page: "# One\n\n**When**: a,\nand b\n\n" + HEAD.split("\n", 1)[1]})


MAKE = "include mk/*.mk\nA := x\nup down: ## u\n\t./scripts/run.sh\ntest-%:\n\techo $(SPEED)\n"
CODE = {
    "Makefile": MAKE,
    "mk/a.mk": "extra:\n\ttrue\n",
    "scripts/run.sh": '#!/bin/sh\n. ./scripts/lib.sh\ncase $1 in --fast) ;; esac\necho "$WORD"\n',
    "scripts/lib.sh": "# --quiet\n",
    "scripts/wrap.sh": '#!/bin/sh\nexec tool "$@"\n',
    "src/app.py": "OTHER_NAME = 1\n",
}


class Code(Repo):
    def test_commands(self):
        for text in ("Run `make nothing`.\n", "```bash\ntrue && X=1 make -s up nothing\n```\n"):
            self.assertIn("nothing", self.found("commands", {**CODE, "a.md": text}))

    def test_right_commands_pass(self):
        text = self.clean(
            "commands",
            {
                **CODE,
                "a.md": "`make up` `make test-all` `make extra` `make <target>` `make -C x y` make nothing\n\n"
                "In the `infra` repository run `make nothing`.\n\nFrom `orrery`:\n\n```sh\nmake nothing\n```\n\n"
                "```bash\ncd ../other\nmake nothing\n```\n\n```yaml\nrun: make nothing\n```\n\n"
                '```bash\necho "make nothing" # make nothing\nmake down > x.log 2>&1\n```\n',
            },
        )
        self.assertIn("not judged: 5", text)

    def test_paths(self):
        self.found("paths", {**CODE, "a.md": "`scripts/gone.sh`\n"})
        self.found("paths", {**CODE, "a.md": "```sh\ncat ./scripts/gone.txt\n```\n"})

    def test_right_paths_pass(self):
        self.clean(
            "paths",
            {
                **CODE,
                ".gitignore": "scripts/out.txt\n",
                "d/scripts/near.sh": "",
                "d/a.md": "`scripts/near.sh` `scripts/run.sh:3` `scripts/out.txt` `scripts/<name>.sh` `scripts/x`\n"
                "`scripts/NNNN-x.md`\n\n```sh\ndate > scripts/new.txt\ncp a scripts/copy.sh\n```\n",
            },
        )

    def test_options(self):
        self.found("options", {**CODE, "a.md": "`scripts/run.sh --slow`\n"})
        self.found("options", {**CODE, "a.md": "```bash\nX=1 bash ./scripts/run.sh a --fas\n```\n"})

    def test_right_options_pass(self):
        self.clean(
            "options",
            {**CODE, "a.md": "`scripts/run.sh --fast` `scripts/run.sh --quiet -- --x` `scripts/wrap.sh --any`\n"},
        )

    def test_variables(self):
        for command in ("NOPE=1 make up", "make up NOPE=1"):
            self.assertIn("NOPE", self.found("variables", {**CODE, "a.md": f"`{command}`\n"}))

    def test_right_variables_pass(self):
        self.clean(
            "variables",
            {**CODE, "a.md": "`WORD=1 make up` `make test-x SPEED=2` `KUBECONFIG=x make up` `OTHER_NAME=1 make up`\n"},
        )

    def test_shell(self):
        self.found("shell", {"a.md": "- x\n\n  ```bash\n  if true; then\n  ```\n"})

    def test_right_shell_passes(self):
        self.clean("shell", {"a.md": "> ```sh\n> echo ok\n> ```\n\n```console\n$ if\n```\n"})


class FoundOnRealPages(Repo):
    def test_the_shared_part_of_naming_is_not_judged_for_code(self):
        page = "<!-- naming:shared:start -->\n`make nothing` `scripts/no.sh`\n<!-- naming:shared:end -->\n"
        for rule in ("commands", "paths"):
            self.clean(rule, {**CODE, "NAMING.md": page})

    def test_a_placeholder_and_what_follows_a_strange_word_are_not_judged(self):
        text = "`make TARGET` `make up -- x.xml`\n\n```\nmake up && make test-a   → green\n```\n"
        self.clean("commands", {**CODE, "a.md": text})

    def test_the_head_of_a_table_and_the_projects_own_name_another_place(self):
        text = "| What (in the `deploy` repository) |\n|---|\n| a |\n| `make nothing` |\n"
        self.clean("commands", {**CODE, "a.md": text, "b.md": "`make nothing` runs the project's own tests.\n"})

    def test_a_title_in_front_matter_an_import_and_a_template_need_no_heading(self):
        self.clean(
            "titles",
            {
                "a.md": "---\ntitle: A\n---\n## Two\n",
                "CLAUDE.md": "@AGENTS.md\n",
                "AGENTS.md": "# A\n",
                ".github/pull_request_template.md": "## What\n",
            },
        )

    def test_a_path_that_is_not_certain_is_not_judged(self):
        text = self.clean(
            "paths",
            {
                **CODE,
                ".gitignore": "scripts/.cache/\n",
                "web/src/test/a.ts": "",
                "src/b.py": "",
                "a.md": "`src/test/` `scripts/.cache/` `scripts/your-thing.sh` `scripts/NAME.sh` `scripts/new.txt`\n"
                "```sh\ndate > scripts/new.txt\n```\n\n```\nM scripts/gone.txt\n```\n\n(infra, `scripts/there.sh`)\n",
            },
        )
        self.assertIn("not judged: 5", text)


class Reviewed(Repo):
    def remote(self, name):
        address = f"https://github.com/lodestar-platform/{name}.git"
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", address], check=True)

    def test_the_shared_markers_count_in_the_root_naming_page_only(self):
        page = "<!-- naming:shared:start -->\n`make nothing`\n<!-- naming:shared:end -->\n"
        self.found("commands", {**CODE, "d/NAMING.md": page})

    def test_a_comment_without_an_end_or_in_indented_code_is_text(self):
        self.found("links", {"a.md": "text <!-- open\n\n[x](gone.md)\n"})
        self.found("links", {"a.md": "text\n\n    <!--\n\n[x](gone.md)\n\n-->\n"})
        self.clean("links", {"a.md": "text <!-- open\n\n[x](gone.md)\n-->\n"})

    def test_a_fence_ends_with_its_quote_and_opens_in_no_indented_code(self):
        self.found("links", {"a.md": "> ```\n> code\n\n[x](gone.md)\n"})
        self.found("links", {"a.md": "text\n\n    ```\n\n[x](gone.md)\n"})
        self.clean("links", {"a.md": "- item\n\n  more\n\n      ```\n      [x](gone.md)\n      ```\n"})

    def test_a_cd_to_the_top_is_judged_on(self):
        for cd in (
            'cd "$(git rev-parse --show-toplevel)"',
            "cd $(git rev-parse --show-toplevel)",
            'ROOT="$(git rev-parse --show-toplevel)"\ncd "${ROOT}"',
            'cd ../x\ncd "$(git rev-parse --show-toplevel)"',
        ):
            self.found("commands", {**CODE, "a.md": f"```bash\n{cd}\nmake nothing\n```\n"})

    def test_what_a_cd_leaves_out_is_counted(self):
        block = '```bash\ncd "${ROOT}"\nscripts/run.sh --slow\nX=1 make up\ncat scripts/a.txt\n```\n'
        self.assertIn("not judged: 4", self.clean("options", {**CODE, "a.md": block}))

    def test_a_bare_word_after_in_names_no_repository(self):
        self.found("commands", {**CODE, "a.md": "This comes from charts and in deploy: `make nothing`.\n"})
        for text in ("In `charts`", "In [infra](https://x.test/)", "In the infra repository", "In infra's page"):
            self.clean("commands", {**CODE, "a.md": f"{text}: `make nothing`.\n"})

    def test_the_website_and_the_organizations_repository_know_their_own_names(self):
        self.clean("commands", {**CODE, "a.md": "In this organization's repository: `make nothing`.\n"})
        self.remote(".github")
        self.found("commands", {})

    def test_the_website_is_its_own_name(self):
        self.remote("lodestar-platform.github.io")
        self.found("commands", {**CODE, "a.md": "In the website repository: `make nothing`.\n"})

    def test_a_reference_definition_ends_after_address_and_title(self):
        self.clean("links", {"a.md": "[Note]: this is text\n"})
        self.found("links", {"a.md": "[r]: gone.md 'A title'\n"})

    def test_a_here_document_is_found_among_words_only(self):
        for line in ("# cat <<EOF", 'echo "<<EOF"', "echo 'a\n<<EOF\n'", "cat <<<EOF", "echo $((1<<n))"):
            self.found("commands", {**CODE, "a.md": f"```bash\n{line}\nmake nothing\n```\n"})
        for line in ("cat <<-'EOF' >x", 'x="$(cat <<EOF'):
            self.clean("commands", {**CODE, "a.md": f"```bash\n{line}\nmake nothing\nEOF\n```\n"})

    def test_only_real_tags_leave_an_anchor(self):
        self.clean("anchors", {"a.md": "## a <= 5 > b\n\n## c <br/> d\n\n[x](#a--5--b) [y](#c--d)\n"})

    def test_a_setext_heading_may_begin_with_emphasis(self):
        self.clean("anchors", {"a.md": "*One* more\n---\n\n-two\n---\n\n[x](#one-more) [y](#-two)\n"})

    def test_a_srcset_is_a_list(self):
        self.clean("links", {"b.png": "", "a.md": '<source srcset="b.png 1x, b.png 2x">\n'})
        self.assertIn("gone.png", self.found("links", {"a.md": '<source srcset="b.png 1x, gone.png 2x">\n'}))

    def test_a_placeholder_is_a_word_for_bash(self):
        block = "```bash\ngit clone <YOUR_REPO_URL> && cd x\nkubectl get <pod name> | grep <v1.2-x>\n```\n"
        self.clean("shell", {"a.md": block})
        for wrong in ("cat < file >", "cat <(ls", "cat <<EOF >"):
            self.found("shell", {"a.md": f"```bash\n{wrong}\n```\n"})

    def test_a_huge_page_or_line_is_a_finding(self):
        for text in ("x\n" * 600_000, "x" * 20_001 + "\n"):
            self.put({"a.md": text, "b.md": "[x](a.md#no)\n"})
            code, out = self.run_it()
            self.assertEqual(code, 1, out)
            self.assertRegex(out, r"a\.md:1 size ")


class Settings(Repo):
    def test_without_settings_links_and_anchors_only(self):
        self.put({"a.md": "### deep [x](gone.md) [y](#no) `make nothing`\n"})
        code, text = self.run_it()
        self.assertEqual(code, 1)
        self.assertEqual({line.split()[1] for line in text.splitlines()[:-1]}, {"links", "anchors"})

    def test_findings_are_sorted(self):
        self.put({"b.md": "[x](no)\n", "a.md": "\n" * 9 + "[x](no)\n\n[y](no2)\n"})
        lines = self.run_it()[1].splitlines()[:-1]
        self.assertEqual([line.split()[0] for line in lines], ["a.md:10", "a.md:12", "b.md:1"])

    def test_exclude_and_allow(self):
        self.put({"f/a.md": "[x](no)\n", "b.md": "[x](no)\n"})
        self.settings(
            ["links"],
            exclude=[{"pattern": "f/*", "reason": "r"}],
            allow=[{"rule": "links", "path": "b.md", "text": "no", "reason": "r"}],
        )
        self.assertEqual(self.run_it()[0], 0)

    def test_what_matches_nothing_is_a_finding(self):
        self.put({"a.md": "# A\n"})
        self.settings(
            ["links"],
            exclude=[{"pattern": "gone/*", "reason": "r"}],
            allow=[{"rule": "links", "path": "a.md", "text": "no", "reason": "r"}],
        )
        code, text = self.run_it()
        self.assertEqual(code, 1)
        self.assertEqual(text.count("tools/docs-check.json:1 settings "), 2, text)

    def test_bad_settings_are_misuse(self):
        self.put({"a.md": "# A\n"})
        for text in (
            "{",
            "[]",
            '{"rule": []}',
            '{"rules": ["link"]}',
            '{"rules": "links"}',
            '{"exclude": [{"pattern": "a.md"}]}',
            '{"allow": [{"rule": "no", "path": "a", "text": "b", "reason": "c"}]}',
            '{"reference": [1]}',
        ):
            self.put({"tools/docs-check.json": text})
            self.assertEqual(self.run_it()[0], 2, text)
        self.assertEqual(self.run_it("--config", str(self.root / "gone.json"))[0], 2)

    def test_misuse(self):
        self.assertEqual(self.run_it("--look")[0], 2)
        self.assertEqual(self.run_it("--root", str(self.root.parent))[0], 2)

    def test_a_page_that_is_not_utf8_cannot_be_read(self):
        self.put({"a.md": b"\xff\n"})
        self.assertEqual(self.run_it()[0], 2)

    def test_a_thousand_pages_take_seconds(self):
        self.put({f"d/{n}.md": f"# P\n\n[x]({n}.md)\n\n```sh\necho {n % 50}\n```\n" for n in range(1000)})
        self.settings(ALL, exclude=[])
        start = time.monotonic()
        self.assertEqual(self.run_it()[0], 0)
        self.assertLess(time.monotonic() - start, 10)

    def test_the_own_pages_are_in_order(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(docs.main(["--root", str(ROOT)]), 0, out.getvalue())


if __name__ == "__main__":
    unittest.main()
