![Amazing-Python-Scripts](https://socialify.git.ci/avinashkranjan/Amazing-Python-Scripts/image?description=1&forks=1&issues=1&language=1&logo=https%3A%2F%2Fuser-images.githubusercontent.com%2F55796944%2F104455539-7258a200-55cd-11eb-90dc-7c9981e73d72.png&owner=1&pulls=1&stargazers=1&theme=Light)

[![GitHub issues](https://img.shields.io/github/issues/avinashkranjan/Amazing-Python-Scripts.svg)](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues)
[![GitHub issues closed](https://img.shields.io/github/issues-closed/avinashkranjan/Amazing-Python-Scripts.svg)](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues?q=is%3Aissue+is%3Aclosed)
[![GitHub pull requests](https://img.shields.io/github/issues-pr/avinashkranjan/Amazing-Python-Scripts.svg)](https://github.com/avinashkranjan/Amazing-Python-Scripts/pulls)
[![GitHub pull requests closed](https://img.shields.io/github/issues-pr-closed/avinashkranjan/Amazing-Python-Scripts.svg)](https://github.com/avinashkranjan/Amazing-Python-Scripts/pulls?q=is%3Apr+is%3Aclosed)
![GitHub repo size](https://img.shields.io/github/repo-size/avinashkranjan/Amazing-Python-Scripts?color=yellow)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<p align="center">
  <a href="#quick-start">Quick start</a> •
  <a href="#run-a-script">Run a script</a> •
  <a href="#command-line">Command line</a> •
  <a href="#as-a-library">As a library</a> •
  <a href="#categories">Categories</a> •
  <a href="#repository-layout">Layout</a> •
  <a href="#contributing">Contributing</a> •
  <a href="SCRIPTS.md">All scripts</a> •
  <a href="docs/USAGE.md">Usage guide</a>
</p>

<h2 align=center id="introduction">📑 Introduction</h2>

A curated collection of **700+ Python scripts**, from basics to advanced automation, sorted into categories and runnable from **one menu**.
Download PDFs, scrape a website, build a bot, play a game or train a model: find a script, run it, read its code and learn from it.

- 🗂️ **Organised:** every script lives in `<Category>/<Script-Name>/`.
- 🧭 **Menu-driven:** browse, search and run any script with the interactive `aps` menu ([#831](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues/831)).
- 📦 **Usable as a library:** `from amazing_scripts import Catalog, run`.
- 🧪 **Isolated dependencies:** `--venv` gives each script its own virtual environment, so scripts never clash.

<h2 align=center id="quick-start">🚀 Quick start</h2>

```bash
git clone https://github.com/avinashkranjan/Amazing-Python-Scripts.git
cd Amazing-Python-Scripts
pip install -e .        # installs the `aps` command (standard library only, no dependencies)
aps                     # opens the interactive menu
```

```text
────────────────────────────────────────────────────────────────────
 Amazing Python Scripts  ·  715 scripts in 18 categories
────────────────────────────────────────────────────────────────────
  1  AI / Machine Learning         (95)  Prediction models, NLP, EDA…
  2  Algorithms & Data Structures  (20)  Sorting, searching, linked…
  3  Audio & Video                 (26)  Record, convert, edit and p…
  …
  /text search   r random   q quit
›
```

Pick a category, then a script, then **Run**, **Run in its own venv**, **Read README** or **Open folder**.

Using `aps` outside a clone (for example, installed from a wheel)? It fetches only the folder of the script you run, using a sparse git checkout, instead of the whole repository. See [docs/USAGE.md](docs/USAGE.md#running-without-a-clone).

<h2 align=center id="run-a-script">▶️ Run a script (new to Python?)</h2>

Every script is a normal Python program in its own folder. Example with the [Age Calculator](Calculators/Age-Calculator/):

**With `aps`** (handles folders and dependencies for you):

```bash
aps search age                          # find it
aps run Calculators/Age-Calculator      # run it
aps run PDF-Merger --venv               # scripts with packages: --venv installs them in a private environment
```

**Without `aps`** (plain Python):

```bash
cd Calculators/Age-Calculator           # 1. go into the script's folder
python -m venv .venv                    # 2. (optional) create a virtual environment …
source .venv/bin/activate               #    … and activate it (Windows: .venv\Scripts\activate)
pip install -r requirements.txt         # 3. install packages, if the folder has a requirements.txt
python Age_Calculator.py                # 4. run the script (the folder's README says which file)
```

Use `python3` instead of `python` if that is what your system calls it. Stuck? See
[Troubleshooting](docs/USAGE.md#troubleshooting).

<h2 align=center id="command-line">🧭 Command line</h2>

| Command | What it does |
|---|---|
| `aps` | Interactive menu |
| `aps categories` | Categories with script counts |
| `aps list -c Games` | Scripts in a category (`--json` for machine-readable output) |
| `aps search pdf merge` | Search names, descriptions, tags and packages |
| `aps info PDF-Merger` | Description, entry file, dependencies, link |
| `aps run PDF-Merger --venv` | Run in a private venv with its dependencies installed |
| `aps run Port-Scanner -- 127.0.0.1` | Pass arguments to the script after `--` |
| `aps readme Hangman` / `aps path Hangman` | Print a README / print the folder |
| `aps random -c Fun` | Surprise me |

Scripts can be named as `Category/Name` or just `Name`, in any case, with spaces or dashes. Typos get suggestions.
The full guide is in **[docs/USAGE.md](docs/USAGE.md)**.

<h2 align=center id="as-a-library">🐍 As a library</h2>

```python
from amazing_scripts import Catalog, run

catalog = Catalog.load()
for script in catalog.search("youtube download", limit=3):
    print(script.id, "-", script.description)

script = catalog.get("Games/Hangman-GUI")
run(script, venv=True)          # returns the script's exit code
```

<h2 align=center id="categories">📂 Categories</h2>

<!-- categories:start -->

| Category | Scripts | What's inside |
|---|---:|---|
| [**AI / Machine Learning**](AI-ML/) | 96 | Prediction models, NLP, EDA notebooks and deep learning. |
| [**Algorithms & Data Structures**](Algorithms/) | 20 | Sorting, searching, linked lists, stacks, queues and visualizers. |
| [**Audio & Video**](Audio-Video/) | 26 | Record, convert, edit and play audio and video. |
| [**Automation**](Automation/) | 31 | Email, SMS, browser automation, voice assistants and scheduled tasks. |
| [**Bots**](Bots/) | 37 | Chatbots and bots for Telegram, Discord, WhatsApp, Instagram and Twitter. |
| [**Calculators & Converters**](Calculators/) | 36 | Calculators plus unit, currency, number and text converters. |
| [**Computer Vision**](Computer-Vision/) | 47 | OpenCV detection, tracking, OCR and recognition. |
| [**Desktop Apps**](Desktop-Apps/) | 26 | GUI productivity apps: clocks, to-do lists, notepads and managers. |
| [**Developer Tools**](Developer-Tools/) | 21 | GitHub helpers, web frameworks, testing and UI toolkits. |
| [**Fun**](Fun/) | 21 | Quotes, jokes, turtle art and other small fun scripts. |
| [**Games**](Games/) | 91 | Terminal, Tkinter and Pygame games, plus AI game agents. |
| [**Image Processing**](Image-Processing/) | 36 | Filters, watermarks, resizing, ASCII art and QR codes. |
| [**Networking**](Networking/) | 27 | IP and DNS tools, speed tests, URL shorteners, servers and downloaders. |
| [**PDF & Documents**](PDF-Documents/) | 30 | PDF, Excel, CSV, JSON and Markdown tools. |
| [**Scrapers**](Scrapers/) | 84 | Web scrapers, price trackers and public data fetchers. |
| [**Security & Cryptography**](Security/) | 35 | Ciphers, password tools, steganography, scanners and recon. |
| [**Social Media**](Social-Media/) | 21 | Downloaders and tools for YouTube, Instagram, LinkedIn, Reddit and more. |
| [**System Utilities**](System-Utilities/) | 35 | File organizers, backups, monitors, notifications and OS helpers. |

<!-- categories:end -->

➡️ **[See every script in SCRIPTS.md](SCRIPTS.md)**, or open a category folder: each one has its own README index.

<h2 align=center id="repository-layout">🏗️ Repository layout</h2>

```text
Amazing-Python-Scripts/
├── AI-ML/ … System-Utilities/   18 category folders
│   └── <Script-Name>/           one script: code, README.md, requirements.txt, optional script.json
├── amazing_scripts/             the `aps` menu, CLI and Python library (+ generated registry.json)
├── tools/build_registry.py      regenerates registry.json, SCRIPTS.md and the category READMEs
├── tools/hooks/                 git-hook checks (size, secrets, syntax, registry, commit message)
├── .husky/                      git hooks: `git config core.hooksPath .husky` or `npm install`
├── .github/                     CI workflows, issue/PR templates, PR labeler, CODEOWNERS, security policy
├── docs/                        usage guide, README template, maintainer notes, old→new path map
├── tests/                       tests for the library and the hooks
├── SCRIPTS.md                   generated index of all scripts
└── pyproject.toml
```

Looking for a script by its **old folder name** (for example `Hangman-Game`)? See **[docs/MIGRATION.md](docs/MIGRATION.md)**.

<h2 align=center id="contributing">👨🏻‍💻 Contributing</h2>

New scripts, fixes and docs are all welcome. The short version:

1. Pick an [issue](https://github.com/avinashkranjan/Amazing-Python-Scripts/issues) or open one with the **Script Addition** template.
2. Add your script as `<Category>/<Your-Script-Name>/` with a `README.md` ([template](docs/README_TEMPLATE.md)) and a `requirements.txt`.
3. Run `python tools/build_registry.py` and `aps run <Category>/<Your-Script-Name>`.
   Tip: `git config core.hooksPath .husky` turns on git hooks that do the checks for you.
4. Open a pull request.

Read **[CONTRIBUTING.md](CONTRIBUTING.md)** for the full guide and the [Code of Conduct](CODE_OF_CONDUCT.md).

<h2 align=center id="contributors">✨ Contributors</h2>

Thanks go to these **wonderful people** 👨🏻‍💻. Contributions of any kind are welcome!

<a href="https://github.com/avinashkranjan/Amazing-Python-Scripts/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=avinashkranjan/Amazing-Python-Scripts" />
</a>

<!-- <h2 align=center id="stargazers">🌟 Stargazers over time</h2>

[![Stargazers over time](https://starchart.cc/avinashkranjan/Amazing-Python-Scripts.svg)](https://starchart.cc/avinashkranjan/Amazing-Python-Scripts) -->

## License

Released under the [GNU License](LICENSE).

<h1 align=center>Happy Coding 👨‍💻</h1>
