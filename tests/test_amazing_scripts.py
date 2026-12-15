"""Tests for the amazing_scripts package (catalog, discovery, CLI, menu, runner)."""

import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from amazing_scripts import CATEGORIES, Catalog, ScriptNotFound
from amazing_scripts import cli, runner
from amazing_scripts.discovery import choose_entry, describe, imports_of, parse_readme
from amazing_scripts.menu import Menu

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def catalog():
    return Catalog.load()


# ------------------------------------------------------------- registry


def test_registry_covers_every_category_folder(catalog):
    on_disk = {
        f"{c}/{p.name}" for c in CATEGORIES for p in (ROOT / c).iterdir() if p.is_dir()}
    assert {s.id for s in catalog} == on_disk


def test_registry_records_are_complete(catalog):
    assert len(catalog) > 600
    for s in catalog:
        assert s.category in CATEGORIES, s.id
        assert s.entry, s.id
        assert s.description, s.id
        assert (ROOT / s.path / s.entry).exists(), s.id


def test_ids_are_unique(catalog):
    ids = [s.id.lower() for s in catalog]
    assert len(ids) == len(set(ids))


# --------------------------------------------------------------- lookup


@pytest.mark.parametrize("name", ["Games/Hangman-GUI", "hangman-gui", "Hangman GUI",
                                  "hangman_gui", "games/hangman-gui/"])
def test_get_accepts_many_spellings(catalog, name):
    assert catalog.get(name).id == "Games/Hangman-GUI"


def test_get_resolves_pre_2_0_folder_names(catalog):
    assert catalog.get("Hangman-Game").id == "Games/Hangman"
    assert catalog.get("9_Typesof_Hash_Craker").id == "Security/Hash-Cracker"
    assert catalog.get(
        "Webcam-(imgcap)").id == "Audio-Video/Webcam-Image-Capture"


def test_get_unknown_suggests(catalog):
    with pytest.raises(ScriptNotFound) as exc:
        catalog.get("hangmn")
    assert "Games/Hangman" in exc.value.suggestions


def test_search_ranks_name_matches_first(catalog):
    hits = catalog.search("pdf merger", limit=3)
    assert hits[0].id == "PDF-Documents/PDF-Merger"


def test_search_filters_by_category(catalog):
    hits = catalog.search("game", category="Games")
    assert hits and all(s.category == "Games" for s in hits)


def test_in_category_is_case_insensitive(catalog):
    assert catalog.in_category("games") == catalog.in_category("Games")


# ------------------------------------------------------------ discovery


def test_parse_readme_skips_noise(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(
        "<!-- a comment that should be ignored entirely -->\n"
        "# Cool Tool\n\n[![badge](x.svg)](y)\n\n"
        "## Installation\n\nRun pip install -r requirements.txt to get started now.\n\n"
        "## About\n\nCool Tool merges many PDF files into a single document quickly.\n")
    info = parse_readme(readme)
    assert info["name"] == "Cool Tool"
    assert info["description"] == "Cool Tool merges many PDF files into a single document quickly."


def test_choose_entry_prefers_main(tmp_path):
    for name in ("helpers.py", "main.py", "config.py"):
        (tmp_path / name).write_text("print(1)\n")
    assert choose_entry(tmp_path, sorted(
        tmp_path.glob("*.py"))).name == "main.py"


def test_choose_entry_uses_folder_name(tmp_path):
    folder = tmp_path / "Pdf-Merger"
    folder.mkdir()
    for name in ("pdf_merger.py", "other.py"):
        (folder / name).write_text("x = 1\n")
    assert choose_entry(folder, sorted(folder.glob("*.py"))
                        ).name == "pdf_merger.py"


def test_imports_of_handles_syntax_errors():
    assert imports_of("import requests\nfrom bs4 import X\nprint 'py2'\n") >= {
        "requests", "bs4"}


def test_describe_script_folder(tmp_path):
    folder = tmp_path / "Games" / "Tiny-Game"
    folder.mkdir(parents=True)
    (folder / "game.py").write_text("import pygame\nimport random\nimport helper\n"
                                    "name = input('Name? ')\n")
    (folder / "helper.py").write_text("")
    (folder / "README.md").write_text("# Tiny\n\nA tiny pygame game about dodging falling blocks.\n")
    (folder /
     "script.json").write_text(json.dumps({"entry": "game.py", "tags": ["fun"]}))
    rec = describe(folder, tmp_path)
    assert rec["path"] == "Games/Tiny-Game"
    assert rec["name"] == "Tiny Game"
    assert rec["entry"] == "game.py"
    # stdlib and local modules excluded
    assert rec["packages"] == ["pygame"]
    assert set(rec["tags"]) >= {"gui", "interactive", "fun"}
    assert rec["description"].startswith("A tiny pygame game")


# ------------------------------------------------------------------ CLI


def test_cli_search_json(capsys):
    assert cli.main(["search", "qr", "code", "--json", "-n", "2"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 2 and all("url" in d for d in data)


def test_cli_unknown_script_exit_code(capsys):
    assert cli.main(["info", "definitely-not-a-script-xyz"]) == 2
    assert "No script named" in capsys.readouterr().err


def test_cli_run_dry_run_passes_args_after_double_dash(capsys):
    assert cli.main(["run", "Security/Password-Generator",
                    "--dry-run", "--", "--length", "9"]) == 0
    out = capsys.readouterr().out.strip()
    assert out.endswith("--length 9")
    assert "Password-Generator" in out


@pytest.mark.parametrize("dependency_options", [(), ("--venv",), ("--install",)])
def test_cli_run_dry_run_with_empty_cache(catalog, capsys, monkeypatch, tmp_path, dependency_options):
    script = catalog.get("PDF-Documents/Text-File-Analyzer")
    cache = tmp_path / "empty cache"

    monkeypatch.setenv("APS_CACHE", str(cache))
    monkeypatch.setattr(runner, "find_repo_root", lambda: None)

    def unexpected_side_effect(*args, **kwargs):
        pytest.fail("Dry-run attempted to fetch, install, or execute")

    monkeypatch.setattr(runner, "fetch", unexpected_side_effect)
    monkeypatch.setattr(runner, "ensure_venv", unexpected_side_effect)
    monkeypatch.setattr(runner, "install", unexpected_side_effect)
    monkeypatch.setattr(runner.subprocess, "call", unexpected_side_effect)
    assert cli.main(["run", script.id, "--dry-run", *dependency_options]) == 0

    output = capsys.readouterr()
    expected_entry = cache / "repo" / script.path / script.entry

    assert f'"{expected_entry}"' in output.out
    assert output.err == ""
    assert not cache.exists()


def test_cli_rejects_unknown_category(capsys):
    with pytest.raises(SystemExit):
        cli.main(["list", "-c", "nope"])


# --------------------------------------------------------------- runner


def test_command_for_notebook_and_django(catalog):
    nb = next(s for s in catalog if s.kind == "notebook")
    cmd = runner.command_for(nb, ROOT / nb.path, "py")
    assert cmd[:3] == ["py", "-m", "notebook"]
    dj = next(s for s in catalog if s.kind == "django")
    assert runner.command_for(dj, ROOT / dj.path, "py")[-1] == "runserver"


def test_run_executes_in_script_folder(tmp_path, monkeypatch):
    folder = tmp_path / "Fun" / "Echo"
    folder.mkdir(parents=True)
    (folder / "main.py").write_text(
        "import os, sys\nopen('out.txt', 'w').write(os.getcwd() + '|' + ' '.join(sys.argv[1:]))\n")
    rec = describe(folder, tmp_path)
    script = Catalog.from_records([rec]).get("Echo")
    monkeypatch.setattr(runner, "locate", lambda s, **kw: folder)
    assert runner.run(script, ["a", "b"], log=lambda m: None) == 0
    cwd, args = (folder / "out.txt").read_text().split("|")
    assert Path(cwd).resolve() == folder.resolve() and args == "a b"


def test_dependency_spec_prefers_requirements(tmp_path, catalog):
    script = replace(catalog.get("Games/Hangman-GUI"), packages=["pygame"])
    args, inferred = runner.dependency_spec(script, tmp_path)
    # no requirements.txt: inferred packages
    assert args == ["pygame"] and inferred
    (tmp_path / "requirements.txt").write_text("requests\n")
    args, inferred = runner.dependency_spec(replace(script, requirements="requirements.txt"),
                                            tmp_path)
    assert args[0] == "-r" and not inferred


# ----------------------------------------------------------------- menu


def test_menu_navigates_and_quits(catalog, capsys, monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False, raising=False)
    answers = iter(["11", "n", "1", "b", "b", "/pdf merger", "b", "q"])
    assert Menu(catalog, input_fn=lambda prompt: next(answers)).start() == 0
    out = capsys.readouterr().out
    assert "Games" in out and "page 2/" in out and "PDF Merger" in out
