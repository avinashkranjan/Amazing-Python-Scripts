#!/usr/bin/env python3
"""Pre-commit checks for Amazing-Python-Scripts (run by .husky/pre-commit).

1. Blocks large files (> 5 MB), binaries and secret files from being committed.
2. Blocks obvious secrets (API keys, tokens, private keys) in added lines.
3. Finds syntax errors and undefined names in staged Python files
   (flake8's fatal checks when flake8 is installed, else py_compile).
4. Regenerates the registry and the generated docs when scripts changed,
   and stages the regenerated files.

Skip once with `git commit --no-verify`, or set SKIP_HOOKS=1.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List

ROOT = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                           text=True, check=True).stdout.strip())
sys.path.insert(0, str(ROOT))

MAX_BYTES = 5 * 1024 * 1024
BLOCKED_NAMES = re.compile(
    r"(^|/)(\.env(\.[\w-]+)?|credentials\.json|token\.json|id_rsa|id_ed25519|"
    r"[^/]*\.(exe|dll|pem|p12|pfx|keystore)|chromedriver[^/]*|geckodriver[^/]*)$", re.I)
ALLOWED_NAMES = re.compile(r"(^|/)\.env\.(example|sample|template)$", re.I)
LEAK_PATTERNS = [
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(
        r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}")),
    ("OpenAI / Anthropic key",
     re.compile(r"\bsk-(ant-|proj-)?[A-Za-z0-9_-]{32,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Telegram bot token", re.compile(r"\b\d{8,10}:AA[0-9A-Za-z_-]{33}\b")),
    ("private key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]
GENERATED = ["amazing_scripts/registry.json",
             "SCRIPTS.md", "README.md", "docs/MIGRATION.md"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT,
                          check=True).stdout


def staged_files(include_renames: bool = False) -> List[str]:
    """Added, copied or modified files; with ``include_renames`` also moved ones.

    Content checks skip pure renames (moving an old file is not adding it),
    but forbidden file names are checked on every path that ends up committed.
    """
    flt = "--diff-filter=ACMR" if include_renames else "--diff-filter=ACM"
    out = git("diff", "--cached", "--name-only", "--find-renames", flt, "-z")
    return [f for f in out.split("\0") if f]


def staged_sizes(files: List[str]) -> dict:
    """Size of each file's staged blob, with one `git cat-file` call."""
    res = subprocess.run(["git", "cat-file", "--batch-check=%(objectsize)"], cwd=ROOT,
                         input="".join(f":{f}\n" for f in files), capture_output=True,
                         text=True, check=True)
    sizes = {}
    for f, line in zip(files, res.stdout.splitlines()):
        sizes[f] = int(line) if line.isdigit() else 0
    return sizes


def red(text: str) -> str:
    return f"\033[31m{text}\033[0m" if sys.stderr.isatty() else text


def check_files(files: List[str], all_paths: List[str]) -> List[str]:
    problems = [f"{f}: binaries, keys and secret files must not be committed"
                for f in all_paths if BLOCKED_NAMES.search(f) and not ALLOWED_NAMES.search(f)]
    sizes = staged_sizes(files)
    for f in files:
        size = sizes.get(f, 0)
        if size > MAX_BYTES:
            problems.append(f"{f}: {size / 1048576:.1f} MB is over the 5 MB limit; "
                            "link to large datasets/models or download them at runtime")
    return problems


def check_leaks() -> List[str]:
    """Report the file and the *kind* of credential found; never the matched text."""
    problems = []
    current = ""
    diff = git("diff", "--cached", "-U0", "--no-color",
               "--find-renames", "--diff-filter=ACMR")
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            for label, pattern in LEAK_PATTERNS:
                if pattern.search(line):
                    problems.append(f"{current}: looks like a {label}. Read it from an "
                                    "environment variable instead")
    return sorted(set(problems))


def check_python(files: List[str]) -> List[str]:
    py = [f for f in files if f.endswith(".py") and (ROOT / f).exists()]
    if not py:
        return []
    flake8 = shutil.which("flake8")
    if flake8:  # syntax errors, undefined names and other fatal errors only
        res = subprocess.run([flake8, "--select=E9,F63,F7,F82", "--show-source", *py],
                             capture_output=True, text=True, cwd=ROOT)
        return [line for line in res.stdout.splitlines() if line.strip()]
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        for f in py:
            res = subprocess.run([sys.executable, "-m", "py_compile", f], capture_output=True,
                                 text=True, cwd=ROOT, env={**os.environ,
                                                           "PYTHONPYCACHEPREFIX": tmp})
            if res.returncode:
                problems.append(res.stderr.strip().splitlines()
                                [-1] + f"  ({f})")
    return problems


def refresh_registry(files: List[str]) -> List[str]:
    from amazing_scripts.categories import CATEGORIES
    touched = any(f.split("/")[0] in CATEGORIES or f.startswith(("amazing_scripts/", "tools/"))
                  or f in ("README.md", "docs/old_paths.json") for f in files)
    if not touched:
        return []
    if sys.version_info < (3, 10):
        print("⚠️  Skipping registry update (needs Python 3.10+). Run "
              "`python3 tools/build_registry.py` with a newer Python before pushing.")
        return []
    res = subprocess.run([sys.executable, "tools/build_registry.py"], capture_output=True,
                         text=True, cwd=ROOT)
    if res.returncode:
        return [(res.stderr or res.stdout).strip()]
    generated = GENERATED + [f"{c}/README.md" for c in CATEGORIES]
    gen = [line[3:] for line in git("status", "--porcelain", "--", *generated).splitlines()
           if line[1] != " "]  # changed in the working tree by the build
    if gen:
        git("add", "--", *gen)
        print(f"🔄 Regenerated and staged: {', '.join(gen)}")
    return []


def main() -> int:
    if os.environ.get("SKIP_HOOKS"):
        return 0
    files, all_paths = staged_files(), staged_files(include_renames=True)
    if not all_paths:
        return 0
    problems = check_files(files, all_paths) + \
        check_leaks() + check_python(files)
    if not problems:
        problems = refresh_registry(all_paths)
    if problems:
        print(red("✋ pre-commit found problems:"), file=sys.stderr)
        for p in problems:
            print(f"   • {p}", file=sys.stderr)
        print("\nFix them and commit again (or use `git commit --no-verify` if you are sure).",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
