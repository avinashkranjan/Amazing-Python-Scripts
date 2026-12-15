# Using Amazing Python Scripts

This guide covers the `aps` menu, the command line and the Python library.
For adding scripts, see [CONTRIBUTING.md](../CONTRIBUTING.md).

- [Install](#install)
- [Interactive menu](#interactive-menu)
- [Command line](#command-line)
- [Dependencies and virtual environments](#dependencies-and-virtual-environments)
- [Python library](#python-library)
- [Running without a clone](#running-without-a-clone)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)

## Install

```bash
git clone https://github.com/avinashkranjan/Amazing-Python-Scripts.git
cd Amazing-Python-Scripts
pip install -e .
```

This installs two equivalent commands, `aps` and `amazing-scripts`. `python -m amazing_scripts` works too.
The tool uses only the Python standard library and needs Python 3.10 or newer.
Individual scripts have their own requirements.

## Interactive menu

```bash
aps
```

| Screen | Keys |
|---|---|
| Categories | `1`–`18` open a category · `/text` search · `r` random script · `q` quit |
| Script list | number opens a script · `n` / `p` next / previous page · `/text` search in the category · `b` back |
| Script | `1` run · `2` run in its own venv · `3` run with arguments · `4` read README · `5` open folder · `b` back |

Typing free text on the category screen also searches. Colours are turned off when output is not a terminal or when `NO_COLOR` is set.

## Command line

| Command | Description |
|---|---|
| `aps categories` | Every category with its script count |
| `aps list [-c CATEGORY] [--json]` | All scripts, or those in one category |
| `aps search WORDS… [-c CATEGORY] [-n LIMIT] [--json]` | Ranked search over names, descriptions, tags, packages and old names |
| `aps info SCRIPT [--json]` | Description, folder, entry file, kind, dependencies, link |
| `aps readme SCRIPT` | Print the script's README |
| `aps path SCRIPT` | Print the script's folder, e.g. `cd "$(aps path Hangman)"` |
| `aps run SCRIPT [--venv \| --install] [--python PY] [--dry-run] [-- ARGS…]` | Run a script |
| `aps fetch SCRIPT` | Download one script's folder (see below) |
| `aps random [-c CATEGORY]` | Pick a random script |

**Naming a script.** Any of these work: `Games/Hangman-GUI`, `Hangman-GUI`, `hangman gui`, or a
pre-2.0 folder name such as `Hangman_Gui` ([full list](MIGRATION.md)). A name that matches several
scripts, or a typo, gets suggestions instead.

**Passing arguments.** Everything after `--` goes to the script:

```bash
aps run Port-Scanner -- 192.168.1.1
aps run Download-Page-As-PDF --venv -- https://example.com
```

**How scripts run.** `aps` starts the script's entry file with the chosen Python. The working
directory is the entry file's folder, so scripts that open files next to themselves still work.
Notebooks open with `python -m notebook <file>`. Django projects run `manage.py runserver` when
you give no arguments. Use `--dry-run` to print the command without fetching the script,
installing dependencies, or running it. If the script is missing locally, the preview shows the
cache path a regular run would use.

## Dependencies and virtual environments

Many scripts need third-party packages. You have three options:

| Option | What happens | When to use |
|---|---|---|
| *(default)* | Runs with the current Python; installs nothing | Standard-library scripts, or you manage packages yourself |
| `--install` | `pip install`s the dependencies into the **current** environment first | You are already in a throwaway venv |
| `--venv` | Creates a private venv for this script (once), installs its dependencies, and runs it there | **Recommended.** Scripts can never break each other or your system Python |

Dependencies come from the script's `requirements.txt`. If a script has none, `aps` installs the
packages **inferred from its imports** (shown under *Needs* in the menu and *packages* in `aps info`)
and prints a note saying so. Inference maps import names to pip names (`cv2` → `opencv-python`,
`bs4` → `beautifulsoup4`, …), but it can miss a package or pin no version. Adding a
`requirements.txt` to that script fixes it for everyone.

Venvs are kept in the cache folder (see [Configuration](#configuration)) and are re-synced when
`requirements.txt` changes. To start over, delete `<cache>/venvs/<Category>__<Script>`.

## Python library

```python
from amazing_scripts import Catalog, run, fetch, CATEGORIES

catalog = Catalog.load()                 # the bundled registry; fast, needs no checkout
len(catalog)                             # 715
[c.key for c in catalog.categories()]    # ['AI-ML', 'Algorithms', …]

games = catalog.in_category("Games")
hits = catalog.search("pdf merge", limit=5)
script = catalog.get("Hangman-GUI")      # raises ScriptNotFound with .suggestions

script.id, script.description, script.entry, script.packages, script.url
script.to_dict()                         # JSON-friendly

code = run(script, ["--flag"], venv=True)  # exit code
run(script, dry_run=True)                # print the command only
folder = fetch(script)                   # download the folder without a clone

live = Catalog.scan()                    # rebuild from the folders on disk instead of the registry
```

Main types:

- `Script`: `slug`, `category`, `name`, `description`, `path`, `entry`, `kind` (`script` / `notebook` / `web` / `django`), `args`, `requirements`, `packages`, `readme`, `tags`, `aliases`; properties `id`, `url`.
- `Catalog`: `load()`, `scan()`, `get()`, `search()`, `in_category()`, `categories()`, `count()`, `random()`; iterable, `len()`.
- `run(script, args=(), *, venv=False, install_deps=False, python=None, dry_run=False) -> int`

## Running without a clone

`aps` searches for the script folders in this order:

1. `$APS_ROOT`
2. the current directory and its parents
3. the folder the package is installed from (an editable install)
4. `<cache>/repo`, a sparse checkout made by `aps fetch`

If the script is not found, `aps run` (without `--dry-run`) and `aps fetch` clone the repository **sparsely**
(`git clone --filter=blob:none --sparse`), check out only that script's folder, and reuse the
checkout next time. This needs `git`.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `APS_ROOT` | auto-detected | Path to a clone of the repository |
| `APS_CACHE` | `~/.cache/amazing-python-scripts` (`%LOCALAPPDATA%\amazing-python-scripts` on Windows) | Venvs and fetched scripts |
| `NO_COLOR` | unset | Turn off colours in the menu |

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'X'` | Run with `--venv`. If it still fails, the inferred packages are incomplete: add a `requirements.txt` to that script (and send a PR!) |
| `No module named '_tkinter'` | Your Python was built without Tk. macOS/Homebrew: `brew install python-tk`; Debian/Ubuntu: `sudo apt install python3-tk` |
| A script asks for an API key, token or password | Read its README (`aps readme <name>`); most read it from an environment variable or a config file |
| Selenium scripts cannot find a driver | Install Chrome or Firefox. Selenium 4.6+ downloads the matching driver automatically |
| `Could not find the Amazing-Python-Scripts folders` | Run inside the clone, set `APS_ROOT`, or let `aps fetch` download the script |
| A script is broken on new Python versions | Please [open an issue](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues/new/choose); see also [#3259](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues/3259) |
