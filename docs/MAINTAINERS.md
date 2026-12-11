# Maintainer notes

How the repository is put together, and what to check when reviewing a pull request.

## Layout

```text
<Category>/<Script-Name>/      the scripts (18 categories, see amazing_scripts/categories.py)
<Category>/README.md           generated index of that category
amazing_scripts/               the installable package (standard library only)
  categories.py                the fixed list of categories: the single source of truth
  discovery.py                 reads a script folder: description, entry point, packages, tags
  catalog.py                   Script / Catalog: load the registry, look up, search
  runner.py                    dependencies (pip / per-script venv), run, sparse fetch
  menu.py                      interactive menu (issue #831)
  cli.py                       `aps` command line
  registry.json                GENERATED: what the menu, CLI and library read at runtime
tools/build_registry.py        regenerates every generated file; `--check` for CI
tools/hooks/                   git-hook logic (pre-commit, commit-msg), called from .husky/
.husky/                        git hooks (Husky, `core.hooksPath` or pre-commit)
.github/                       workflows, issue/PR templates, labeler, CODEOWNERS, SECURITY.md
docs/old_paths.json            pre-2.0 folder name → new path (hand-maintained, frozen)
docs/MIGRATION.md              GENERATED from old_paths.json
SCRIPTS.md                     GENERATED index of all scripts
tests/                         pytest suite for the package
```

## Generated files

`python tools/build_registry.py` writes:

| File | Source |
|---|---|
| `amazing_scripts/registry.json` | `discovery.describe()` for every script folder, plus aliases from `docs/old_paths.json` |
| `SCRIPTS.md`, `<Category>/README.md` | the registry |
| the block between `<!-- categories:start -->` and `<!-- categories:end -->` in `README.md` | the registry |
| `docs/MIGRATION.md` | `docs/old_paths.json` |

The output is deterministic (no timestamps), so `--check` can compare it byte for byte.
The **Registry** workflow runs `--check` on every PR, and it fails when a contributor forgot to
regenerate. The fix is always `python tools/build_registry.py` and a commit of the result.

The build also **validates** the tree. It fails when:

- a top-level folder is neither a category nor a known tool folder (`amazing_scripts`, `docs`, `tools`, `tests`);
- a script folder has no `.py` or `.ipynb` file;
- a script folder name contains spaces, brackets, apostrophes, `&` or `,`.

## How discovery works

For each `<Category>/<Script>/` folder (`amazing_scripts/discovery.py`):

| Field | Rule |
|---|---|
| `name` | `script.json` `name`, else the folder name with dashes turned into spaces |
| `description` | `script.json`, else the first real sentence of the README (badges, code, tables, HTML comments, setup sections and instructions are skipped), else the entry file's docstring or header comment |
| `entry` | `script.json`, else `manage.py`, else `main.py`/`app.py`/`run.py`/…, else a file named like the folder, else the only or `__main__` file, else the largest; falls back to the first notebook |
| `kind` | `django` (manage.py), `notebook` (.ipynb), `web` (imports Flask/FastAPI/Streamlit…), else `script` |
| `requirements` | `requirements.txt` (or `requirement*.txt`) in the folder or one level down |
| `packages` | third-party imports (AST) minus the standard library and local modules, mapped to pip names via `PIP_NAMES` |
| `tags` | `gui`, `web`, `notebook`, `cli-args`, `interactive`, plus `script.json` tags |

When a description or entry point is wrong, prefer fixing the script's README; otherwise add a
`script.json`. Improve the heuristics in `discovery.py` only when the fix applies to many scripts,
then review the diff of `registry.json`.

## Reviewing a script PR

- [ ] It sits in the right category, in a `Title-Case-With-Dashes` folder (CI enforces the characters).
- [ ] It is not a duplicate: `aps search <keywords>`.
- [ ] README follows [the template](README_TEMPLATE.md); the first sentence is a real description.
- [ ] `requirements.txt` exists if any third-party package is imported (compare with `aps info <script>` → *packages*).
- [ ] No secrets, binaries, or files over ~5 MB.
- [ ] Scrapers, bots and security tools are for legitimate use and the README says so.
- [ ] CI is green: Registry check, tests, lint.

## Continuous integration

| Workflow | Runs on | Does |
|---|---|---|
| `registry.yml` | PRs and pushes to `main` | `build_registry.py --check`; **every script compiles** (Python 3.12); `pytest` and a CLI smoke test on Python 3.10 and 3.14 |
| `py_lint.yml` | PRs to `main` | flake8 on `amazing_scripts/`, `tools/`, `tests/`, plus error checks on scripts a PR adds or edits (moves are skipped) |
| `codeql.yml` | pushes, PRs, weekly | CodeQL security scanning (Python, JavaScript) |
| `labeler.yml` | PRs | labels PRs `category: <Folder>`, `aps tool`, `documentation`, `dependencies`, `github-actions` (rules in `.github/labeler.yml`) |
| `auto-assign.yml` | issue comments | `/assign` assigns the commenter, `/unassign` removes them |
| `auto-comment.yml` | issues and PRs | welcome, assigned, closed and merged comments |
| `stale.yml` | daily | marks PRs inactive for 7 days as stale and closes them 7 days later (issues untouched) |
| `lock.yml`, `hacktoberfest.yml` | new issues | GSSoC-era issue locking; Hacktoberfest labels |

Other automation in `.github/`:

- `dependabot.yml`: monthly grouped updates of the GitHub Actions versions.
- `CODEOWNERS`: requests a review from the maintainer for changes to tooling (`amazing_scripts/`, `tools/`, `.github/`, `.husky/`).
- `ISSUE_TEMPLATE/`: bug, feature, script addition, documentation and code-style forms. Blank issues are off, and security reports go to private advisories (`SECURITY.md`).

> **Note:** `lock.yml` still locks every new issue unless it has the `gssoc23` label.
> GSSoC'23 is over, so consider removing or updating this workflow.

## Git hooks

`.husky/pre-commit`, `.husky/commit-msg` and `.husky/pre-push` are thin shell wrappers around
`tools/hooks/pre_commit.py`, `tools/hooks/commit_msg.py` and `tools/build_registry.py --check`.
They are standard library only, so contributors do not need Node: `git config core.hooksPath .husky`
is enough. Husky (`npm install`) and pre-commit (`.pre-commit-config.yaml`) are optional alternatives.
Content checks skip pure renames, so moving old large files does not trip the size limit.

The old **DataBase Updater** workflow, which parsed PR descriptions and pushed `datastore.json`
to `master` and `gh-pages`, was removed together with `Master Script/`. The registry is now
built from the files themselves, so the PR template no longer carries metadata.

## Website (`gh-pages`)

The `gh-pages` branch used to read `datastore.json`. To keep the website current, have it read
`amazing_scripts/registry.json` from `main`
(`https://raw.githubusercontent.com/avinashkranjan/Amazing-Python-Scripts/main/amazing_scripts/registry.json`).
Its shape is `{"schema": 1, "categories": [...], "scripts": [...]}`; see `Script` in `catalog.py` for the fields.

## Releasing the package

1. Bump `__version__` in `amazing_scripts/__init__.py`.
2. `python tools/build_registry.py --check && pytest`
3. `python -m build` and upload with `twine upload dist/*`. Only the package and
   `registry.json` are included; the scripts stay on GitHub, and `aps fetch` downloads them on demand.
