#!/usr/bin/env python3
"""Commit-message check (run by .husky/commit-msg).

Keeps history readable without being strict:
- the subject (first line) must be 10-100 characters,
- and must say more than "update", "fix", "changes" or a file name.
Merge, revert, fixup and squash commits are always accepted.
"""

import re
import sys

LAZY = re.compile(r"^(update[sd]?|fix(e[sd])?|change[sd]?|commit|wip|done|minor( changes?)?|"
                  r"added?|test(ing)?|[\w.-]+\.(py|md|txt|json))\.?$", re.I)


def main(path: str) -> int:
    with open(path, encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if not ln.startswith("#")]
    subject = next((ln.strip() for ln in lines if ln.strip()), "")
    if re.match(r"^(Merge|Revert|fixup!|squash!|amend!)", subject):
        return 0
    problems = []
    if len(subject) < 10 or LAZY.match(subject):
        problems.append("Describe the change, e.g. \"Add PDF Splitter script (#1234)\" "
                        "or \"Fix crash in Hangman GUI on empty guess\".")
    if len(subject) > 100:
        problems.append(f"Keep the first line under 100 characters (it has {len(subject)}). "
                        "Put details in the body after a blank line.")
    if problems:
        print(f"✋ Commit message: {subject!r}", file=sys.stderr)
        for p in problems:
            print(f"   • {p}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
