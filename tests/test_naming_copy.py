"""tools/naming_copy.py, without a network. Run: python3 -m unittest discover -s tests"""

import contextlib
import importlib.util
import io
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("naming_copy", ROOT / "tools" / "naming_copy.py")
naming = importlib.util.module_from_spec(spec)
spec.loader.exec_module(naming)

PLAIN = f"<!-- lodestar-naming 1.0.0 sha256={'0' * 64} -->\n# N\n{naming.START}\nrule\n{naming.END}\n"


class Copies(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "NAMING.md"
        self.file.write_text(PLAIN)
        self.run_it("seal", "1.2.0", str(self.file))
        self.sealed = self.file.read_text()

    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = naming.main(list(args))
        return code, out.getvalue()

    def drift(self, answers):
        def fetch(name):
            answer = answers.get(name, self.sealed)
            if isinstance(answer, Exception):
                raise answer
            return answer

        with mock.patch.object(naming, "fetch", fetch):
            return self.run_it("drift", str(self.file))

    def test_the_repositorys_own_file_is_sealed(self):
        self.assertEqual(self.run_it("check", str(ROOT / "NAMING.md"))[0], 0)

    def test_seal_changes_line_1_only(self):
        self.assertEqual(self.sealed.split("\n")[1:], PLAIN.split("\n")[1:])
        self.assertRegex(self.sealed, r"\A<!-- lodestar-naming 1\.2\.0 sha256=[0-9a-f]{64} -->\n")
        self.assertEqual(self.run_it("check", str(self.file))[0], 0)

    def test_an_edited_shared_part_is_found(self):
        self.file.write_text(self.sealed.replace("rule", "rule!"))
        code, text = self.run_it("check", str(self.file))
        self.assertEqual(code, 1)
        self.assertIn("edited by hand", text)

    def test_the_repositorys_own_section_is_free(self):
        self.file.write_text(self.sealed.replace("# N", "# Mine"))
        self.assertEqual(self.run_it("check", str(self.file))[0], 0)

    def test_what_cannot_be_read_is_no_pass(self):
        for text in ("", "# N\n", self.sealed.replace(naming.END, ""), self.sealed + naming.START + "\n"):
            self.file.write_text(text)
            self.assertEqual(self.run_it("check", str(self.file))[0], 2, text)
        self.assertEqual(self.run_it("check", str(self.file) + ".gone")[0], 2)

    def test_misuse(self):
        for args in ([], ["look"], ["seal"], ["seal", "1.2"], ["check", "a", "b"]):
            self.assertEqual(self.run_it(*args)[0], 2, args)

    def test_equal_copies_pass(self):
        self.assertEqual(self.drift({})[0], 0)

    def test_an_old_copy_is_named(self):
        old = self.sealed.replace("rule", "old rule")
        old = re.sub("sha256=[0-9a-f]+", "sha256=" + naming.checksum(old), old).replace("1.2.0", "1.1.0")
        code, text = self.drift({"infra": old})
        self.assertEqual(code, 1)
        self.assertIn("infra: version 1.1.0, and the source has 1.2.0", text)

    def test_an_edited_copy_is_named(self):
        code, text = self.drift({"charts": self.sealed.replace("rule", "mine")})
        self.assertEqual(code, 1)
        self.assertIn("charts: the shared part", text)

    def test_a_copy_that_does_not_answer_is_no_pass(self):
        code, text = self.drift({"pipelines": OSError("away")})
        self.assertEqual(code, 2)
        self.assertIn("pipelines: away", text)


if __name__ == "__main__":
    unittest.main()
