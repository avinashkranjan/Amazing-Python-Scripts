"""Tests for the git-hook checks in tools/hooks/."""

import importlib.util
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parent.parent / "tools" / "hooks"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HOOKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pre_commit = _load("pre_commit")
commit_msg = _load("commit_msg")


@pytest.mark.parametrize("path, blocked", [
    ("Bots/X/chromedriver.exe", True),
    ("Bots/X/chromedriver", True),
    ("Bots/X/.env", True),
    ("Bots/X/.env.production", True),
    ("Bots/X/.env.example", False),
    ("Security/X/server.pem", True),
    ("Security/X/credentials.json", True),
    ("Games/X/main.py", False),
    ("Games/X/environment.py", False),
])
def test_blocked_names(path, blocked):
    hit = bool(pre_commit.BLOCKED_NAMES.search(path)
               ) and not pre_commit.ALLOWED_NAMES.search(path)
    assert hit is blocked


@pytest.mark.parametrize("line, kind", [
    ('token = "ghp_' + "a" * 36 + '"', "GitHub token"),
    ("key = 'AKIA" + "ABCDEFGHIJKLMNOP" + "'", "AWS access key"),
    ("OPENAI_API_KEY = 'sk-proj-" + "x" * 40 + "'", "OpenAI / Anthropic key"),
    # split so the hook ignores it
    ("-----BEGIN RSA " + "PRIVATE KEY-----", "private key"),
])
def test_secret_patterns_match(line, kind):
    assert any(label == kind and rx.search(line)
               for label, rx in pre_commit.LEAK_PATTERNS)


@pytest.mark.parametrize("line", [
    "api_key = os.environ['OPENAI_API_KEY']",
    "BOT_TOKEN = 'YOUR_BOT_TOKEN'",
    "password = getpass()",
])
def test_secret_patterns_ignore_placeholders(line):
    assert not any(rx.search(line) for _, rx in pre_commit.LEAK_PATTERNS)


@pytest.mark.parametrize("message, ok", [
    ("Add PDF Splitter script (#1234)", True),
    ("Fix crash in Hangman GUI on empty guess", True),
    ("Merge branch 'main' into feature", True),
    ("fixup! Add PDF Splitter", True),
    ("update", False),
    ("Fixed.", False),
    ("main.py", False),
    ("short", False),
    ("x" * 120, False),
])
def test_commit_messages(tmp_path, message, ok):
    f = tmp_path / "COMMIT_EDITMSG"
    f.write_text(f"{message}\n\n# Please enter the commit message\n")
    assert (commit_msg.main(str(f)) == 0) is ok
