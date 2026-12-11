# Contributing to Amazing Python Scripts

Thanks for helping! New scripts, bug fixes, better READMEs and missing `requirements.txt`
files are all welcome. **No contribution is too small.**

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

- [What we accept](#what-we-accept)
- [Workflow](#workflow)
- [Adding a script](#adding-a-script)
- [Choosing a category](#choosing-a-category)
- [Checklist](#checklist)
- [Git hooks](#git-hooks)
- [Working on the `aps` tool](#working-on-the-aps-tool)

## What we accept

- ✅ Useful or educational Python scripts that are **not already in the repo**. Search first: `aps search <idea>`.
- ✅ Fixes: broken scripts, missing or wrong `requirements.txt`, unclear READMEs, Python 3.12+ compatibility.
- ❌ Near-copies of existing scripts. Improve the existing one instead.
- ❌ Projects that are not Python, malware, credential stealers, or tools for spamming or harassment.
- ❌ Large files: datasets, models or videos over ~5 MB. Link to them, or download them at runtime.
- ❌ Committed secrets (API keys, tokens, passwords) or binaries (`.exe`, `chromedriver`).

## Workflow

1. **Find or open an issue.** Every change needs one. Use the *Script Addition* template for new
   scripts and wait to be assigned.
2. **Fork and clone.**
   ```bash
   git clone https://github.com/<your-username>/Amazing-Python-Scripts.git
   cd Amazing-Python-Scripts
   git remote add upstream https://github.com/avinashkranjan/Amazing-Python-Scripts.git
   pip install -e ".[dev]"
   git config core.hooksPath .husky   # turn on the git hooks (or: npm install)
   ```
3. **Branch** from an up-to-date `main`:
   ```bash
   git fetch upstream && git checkout -b add-pdf-splitter upstream/main
   ```
4. **Make your change.** For new scripts, see below.
5. **Regenerate and test.**
   ```bash
   python tools/build_registry.py           # updates registry.json, SCRIPTS.md and the category README
   aps run <Category>/<Your-Script> --venv  # proves it runs from a clean environment
   ```
6. **Commit** with a clear message (one logical change per PR) and **push**:
   ```bash
   git add <Category>/<Your-Script> amazing_scripts/registry.json SCRIPTS.md <Category>/README.md README.md
   git commit -m "Add PDF Splitter script (#1234)"
   git push -u origin add-pdf-splitter
   ```
7. **Open a pull request** against `main`, fill in the template, and link the issue.

New to Git? See [Forking a repo](https://docs.github.com/en/get-started/quickstart/fork-a-repo) and
[Creating a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request).

## Adding a script

Put it in its **own folder inside a category**:

```text
<Category>/<Your-Script-Name>/
├── README.md          required: copy docs/README_TEMPLATE.md
├── requirements.txt   required if you use any third-party package (pin versions, e.g. requests==2.32.3)
├── main.py            your entry point (any name; see below)
├── script.json        optional: overrides what the menu shows
└── …                  helper modules, small sample files, screenshots
```

**Folder name.** `Title-Case-With-Dashes`, letters, digits and `-` only, and descriptive:
`PDF-Splitter`, `Weather-Telegram-Bot`. No spaces, brackets or apostrophes; CI rejects them.

**Entry point.** `aps` finds it automatically. In order, it prefers: `main.py`, `app.py`, `run.py`,
a file named like the folder, the only `.py` file, the only file with `if __name__ == "__main__"`.
Notebooks (`.ipynb`) and Django projects (`manage.py`) are detected too. If the guess is wrong,
set `entry` in `script.json`.

**Code.**

- Put the work in functions, and guard the run with `if __name__ == "__main__":`.
- Prefer `argparse` for inputs; fall back to `input()` prompts with defaults.
- Read secrets from environment variables (`os.environ["MY_API_KEY"]`) and document them in the README.
- Open files relative to the script: `Path(__file__).parent / "data.csv"`.
- Keep it working on current Python (3.8–3.13): no `distutils`, no Python 2 syntax.

**`script.json` (optional).** Only needed to override the automatic detection:

```json
{
  "description": "Splits a PDF into single pages or page ranges.",
  "entry": "src/splitter.py",
  "args": ["--help"],
  "tags": ["cli"]
}
```

| Key | Meaning |
|---|---|
| `description` | One sentence for the menu and indexes (default: the first sentence of the README) |
| `name` | Display name (default: the folder name with spaces) |
| `entry` | Path of the file to run, relative to the folder |
| `args` | Default arguments when the user gives none |
| `tags` | Extra tags; `gui`, `web`, `notebook`, `cli-args` and `interactive` are detected automatically |

**Never hand-edit** `SCRIPTS.md`, `<Category>/README.md`, `amazing_scripts/registry.json`, `docs/MIGRATION.md`
or the categories table in `README.md`. They are generated, and CI fails if they are out of date.

## Choosing a category

| Folder | Put here |
|---|---|
| `AI-ML` | ML models, NLP, data-science notebooks, LLM apps |
| `Algorithms` | Data structures, sorting/searching, algorithm visualizers |
| `Audio-Video` | Audio/video recording, conversion, editing, players, TTS/STT |
| `Automation` | Email/SMS senders, browser automation, schedulers, voice assistants |
| `Bots` | Chatbots, and Telegram/Discord/WhatsApp/Instagram/Twitter bots |
| `Calculators` | Calculators and converters (units, currency, number bases, Morse…) |
| `Computer-Vision` | OpenCV detection, tracking, OCR, recognition |
| `Desktop-Apps` | GUI productivity apps: clocks, to-do, notes, managers |
| `Developer-Tools` | GitHub helpers, API/web frameworks, testing, UI toolkits |
| `Fun` | Small fun scripts: quotes, jokes, turtle art |
| `Games` | Games and game-playing AI |
| `Image-Processing` | Filters, watermarks, resizing, ASCII art, QR codes |
| `Networking` | IP/DNS tools, speed tests, URL shorteners, servers, downloaders |
| `PDF-Documents` | PDF, Word, Excel, CSV, JSON, Markdown tools |
| `Scrapers` | Web scrapers, price trackers, public data and API fetchers |
| `Security` | Ciphers, password tools, steganography, scanners (for **authorised** testing only) |
| `Social-Media` | Social-media downloaders, profile tools, platform APIs (not bots) |
| `System-Utilities` | Files, folders, backups, OS info, monitors, notifications |

Not sure? Pick the closest one and say so in the PR; a maintainer will move it if needed.
A new category needs an issue first. Then add it to
[`amazing_scripts/categories.py`](amazing_scripts/categories.py).

## Checklist

- [ ] The folder is `<Category>/<Title-Case-Name>/` and holds a `README.md` based on the template.
- [ ] The README's first sentence describes the script.
- [ ] `requirements.txt` lists every third-party package.
- [ ] `aps run <Category>/<Name> --venv` works.
- [ ] I ran `python tools/build_registry.py` and committed the generated files.
- [ ] No secrets, binaries or large files.

## Git hooks

The repository ships git hooks in [`.husky/`](.husky/). They catch the most common review comments
before you push. Turn them on once per clone, in any of these three ways:

| You have | Run |
|---|---|
| Just git and Python | `git config core.hooksPath .husky` |
| Node.js | `npm install` (installs [Husky](https://typicode.github.io/husky/)) |
| [pre-commit](https://pre-commit.com) | `pre-commit install --hook-type pre-commit --hook-type commit-msg --hook-type pre-push` |

| Hook | Checks |
|---|---|
| `pre-commit` | blocks files over 5 MB, binaries (`.exe`, `chromedriver`), key and `.env` files, and API keys or tokens in added lines; finds syntax errors and undefined names in the Python files you changed; regenerates and stages the registry and indexes when scripts changed |
| `commit-msg` | asks for a descriptive subject (10–100 characters; not just "update" or "fix") |
| `pre-push` | checks that the generated files are up to date, so CI passes |

The hook logic lives in [`tools/hooks/`](tools/hooks/). Skip the hooks once with `git commit --no-verify`, or set `SKIP_HOOKS=1`.

## Working on the `aps` tool

The menu, CLI and library live in [`amazing_scripts/`](amazing_scripts/), with tests in [`tests/`](tests/).
See [docs/MAINTAINERS.md](docs/MAINTAINERS.md) for how the pieces fit together.

```bash
pip install -e ".[dev]"
pytest
python tools/build_registry.py --check
```
