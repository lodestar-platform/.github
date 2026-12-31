#!/usr/bin/env python3
"""The shared part of NAMING.md: seal it, check a copy of it, or look for old copies.

Usage: python3 -I tools/naming_copy.py seal VERSION [FILE]
       python3 -I tools/naming_copy.py check [FILE]
       python3 -I tools/naming_copy.py drift [FILE]

  seal   write VERSION and the checksum of the shared part on line 1
  check  exit 1 when the shared part and line 1 do not belong together
  drift  compare FILE with the public copies on GitHub, exit 1 when one is old or was edited

FILE is NAMING.md of the working folder when it is not given. A repository with a copy keeps this script beside it.
Exit codes: 0 in order, 1 a finding (one line each), 2 misuse or a copy that cannot be read
"""

import hashlib
import re
import sys
import urllib.request
from pathlib import Path

START, END = "<!-- naming:shared:start -->", "<!-- naming:shared:end -->"
HEADER = re.compile(r"<!-- lodestar-naming (\d+\.\d+\.\d+) sha256=([0-9a-f]{64}) -->")
# The public copies. `deploy` is private and a repository outside the organization checks itself.
COPIES = ("infra", "pipelines", "charts", "lodestar-platform.github.io")
ADDRESS = "https://raw.githubusercontent.com/lodestar-platform/{}/main/NAMING.md"


class Unreadable(Exception):
    pass


def shared(text: str) -> str:
    """The lines between the two markers, without them."""
    lines = text.splitlines(keepends=True)
    bare = [line.rstrip("\n") for line in lines]
    if bare.count(START) != 1 or bare.count(END) != 1 or bare.index(START) > bare.index(END):
        raise Unreadable("the shared part does not stand between its two markers, once")
    return "".join(lines[bare.index(START) + 1 : bare.index(END)])


def checksum(text: str) -> str:
    return hashlib.sha256(shared(text).encode()).hexdigest()


def header(text: str) -> tuple[str, str]:
    """(version, checksum) of line 1."""
    found = HEADER.fullmatch(text.split("\n", 1)[0])
    if not found:
        raise Unreadable("line 1 is not `<!-- lodestar-naming X.Y.Z sha256=... -->`")
    return found[1], found[2]


def problem(text: str) -> str:
    """Why the copy is not in order, or nothing."""
    version, written = header(text)
    if checksum(text) != written:
        return f"the shared part is not the one of version {version}: it was edited by hand"
    return ""


def fetch(name: str) -> str:
    with urllib.request.urlopen(ADDRESS.format(name), timeout=30) as answer:
        return answer.read().decode()


def drift(text: str) -> tuple[list[str], list[str]]:
    """(findings, copies that could not be read)."""
    findings, unread = [], []
    version, written = header(text)
    for name in COPIES:
        try:
            copy = fetch(name)
            theirs, _ = header(copy)
            wrong = problem(copy)
        except (OSError, UnicodeDecodeError, Unreadable) as error:
            unread.append(f"{name}: {error}")
            continue
        if wrong:
            findings.append(f"{name}: {wrong}")
        elif checksum(copy) != written:
            findings.append(f"{name}: version {theirs}, and the source has {version}")
    return findings, unread


def main(args: list[str]) -> int:
    action = args[0] if args else ""
    rest = args[1:]
    version = rest.pop(0) if action == "seal" and rest else ""
    if action not in ("seal", "check", "drift") or len(rest) > 1:
        print(__doc__, file=sys.stderr)
        return 2
    if action == "seal" and not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print("naming_copy: seal needs a version X.Y.Z", file=sys.stderr)
        return 2
    path = Path(rest[0] if rest else "NAMING.md")
    try:
        text = path.read_text(encoding="utf-8")
        if action == "seal":
            header(text)
            body = text.split("\n", 1)[1]
            path.write_text(f"<!-- lodestar-naming {version} sha256={checksum(text)} -->\n{body}", encoding="utf-8")
            print(f"sealed: {path}, version {version}")
            return 0
        wrong = problem(text)
        findings, unread = ([wrong], []) if wrong else drift(text) if action == "drift" else ([], [])
    except (OSError, UnicodeDecodeError, Unreadable) as error:
        print(f"naming_copy: {path}: {error}", file=sys.stderr)
        return 2
    for line in findings + unread:
        print(f"naming_copy: {line}", file=sys.stderr)
    if findings:
        return 1
    if unread:
        return 2
    print(
        f"ok: {path} is version {header(text)[0]}" + (f", and so are {len(COPIES)} copies" if action == "drift" else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
