"""Scan ``<Category>/<Script-Name>/`` folders and describe each script.

Discovery is heuristic: it reads the README for a name and description,
guesses the entry point, finds a requirements file and infers third-party
imports. A script can override any guess with an optional ``script.json``
in its folder, for example::

    {
      "name": "Password Generator",
      "description": "Generate strong random passwords.",
      "entry": "src/main.py",
      "args": ["--length", "16"],
      "tags": ["cli"]
    }
"""

from __future__ import annotations

import ast
import json
import os
import re
import sys
import warnings
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

META_FILE = "script.json"

# Import name -> pip package name, for the imports whose names differ.
PIP_NAMES: Dict[str, str] = {
    "cv2": "opencv-python", "PIL": "Pillow", "bs4": "beautifulsoup4",
    "sklearn": "scikit-learn", "yaml": "PyYAML", "skimage": "scikit-image",
    "dotenv": "python-dotenv", "telegram": "python-telegram-bot",
    "docx": "python-docx", "pptx": "python-pptx", "fitz": "PyMuPDF",
    "Crypto": "pycryptodome", "speech_recognition": "SpeechRecognition",
    "googleapiclient": "google-api-python-client", "github": "PyGithub",
    "dateutil": "python-dateutil", "serial": "pyserial", "usb": "pyusb",
    "win32api": "pywin32", "win32con": "pywin32", "win32gui": "pywin32",
    "pywintypes": "pywin32", "wx": "wxPython", "magic": "python-magic",
    "jwt": "PyJWT", "attr": "attrs", "Levenshtein": "python-Levenshtein",
    "discord": "discord.py", "tensorflow_hub": "tensorflow-hub",
    "pytube": "pytube", "youtube_dl": "youtube-dl", "yt_dlp": "yt-dlp",
    "mediapipe": "mediapipe", "keras": "keras", "torch": "torch",
    "googletrans": "googletrans", "translate": "translate",
    "playsound": "playsound", "pyttsx3": "pyttsx3", "gtts": "gTTS",
    "moviepy": "moviepy", "PyPDF2": "PyPDF2", "pypdf": "pypdf",
    "tweepy": "tweepy", "instaloader": "instaloader", "praw": "praw",
    "openai": "openai", "anthropic": "anthropic", "plyer": "plyer",
    "pyautogui": "pyautogui", "pynput": "pynput", "psutil": "psutil",
    "qrcode": "qrcode", "pyqrcode": "PyQRCode", "png": "pypng",
    "customtkinter": "customtkinter", "ttkbootstrap": "ttkbootstrap",
    "PyQt5": "PyQt5", "PyQt6": "PyQt6", "kivy": "kivy",
    "OpenSSL": "pyOpenSSL", "nmap": "python-nmap", "whois": "python-whois",
    "scapy": "scapy", "speedtest": "speedtest-cli", "forex_python": "forex-python",
}

GUI_MODULES = {"tkinter", "Tkinter", "customtkinter", "ttkbootstrap", "pygame",
               "PyQt5", "PyQt6", "PySide2", "PySide6", "kivy", "wx", "turtle",
               "pygame_gui", "arcade", "pyglet", "ursina", "flet", "eel"}
WEB_MODULES = {"flask", "django", "fastapi",
               "streamlit", "gradio", "dash", "bottle"}

_IGNORED_DIRS = {"__pycache__", ".git", "venv", ".venv", "env", "node_modules",
                 "migrations", "tests", "test", "static", "templates", "assets",
                 "images", "img", "data", "dataset", "datasets", "docs"}
_NON_ENTRY = re.compile(
    r"^(setup|conftest|__init__|config|configs?|settings|constants|utils?|helpers?|"
    r"secrets?|credentials|keys?|creds?|wsgi|asgi|urls|models|forms|admin|apps|views|"
    r"serializers|words|data|test_.*|.*_test|tests?)\.py$", re.I)
_PREFERRED = ["main.py", "app.py", "run.py",
              "__main__.py", "script.py", "start.py", "gui.py"]
_README = re.compile(r"^readme(\.(md|markdown|txt|rst))?$", re.I)
_REQ = re.compile(r"^requirements?([-_.]\w+)?\.txt$", re.I)


def stdlib_modules() -> Set[str]:
    names = set(getattr(sys, "stdlib_module_names", ())
                ) | set(sys.builtin_module_names)
    if not names:  # Python < 3.10 fallback: a small, common subset.
        names = {"os", "sys", "re", "json", "time", "datetime", "random", "math",
                 "subprocess", "pathlib", "shutil", "tkinter", "turtle", "csv",
                 "argparse", "collections", "itertools", "functools", "typing",
                 "socket", "threading", "urllib", "http", "email", "smtplib",
                 "sqlite3", "logging", "string", "hashlib", "base64", "uuid",
                 "glob", "io", "platform", "getpass", "webbrowser", "unittest"}
    # Modules removed from newer Pythons still count as standard library, so
    # the registry is identical whichever Python 3.10+ builds it.
    removed = {"distutils", "imp", "asynchat", "asyncore", "smtpd", "cgi", "cgitb", "crypt",
               "imghdr", "mailcap", "msilib", "nis", "nntplib", "ossaudiodev", "pipes",
               "sndhdr", "spwd", "sunau", "telnetlib", "uu", "xdrlib", "lib2to3", "audioop",
               "chunk", "binhex", "formatter", "parser", "symbol", "macpath"}
    py2 = {"Tkinter", "tkMessageBox", "tkFileDialog", "ttk", "ConfigParser", "urllib2",
           "urlparse", "httplib", "cPickle", "StringIO", "Queue", "commands", "thread"}
    return names | removed | py2 | {"__future__"}


# ----------------------------------------------------------------- README


def find_readme(folder: Path) -> Optional[Path]:
    for p in sorted(folder.iterdir()):
        if p.is_file() and _README.match(p.name):
            return p
    return None


_MD_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_HTML = re.compile(r"<[^>]+>")
_EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]")


def _clean(text: str) -> str:
    text = _MD_LINK.sub(r"\1", text)
    text = _HTML.sub("", text)
    text = _EMOJI.sub("", text)
    text = re.sub(r"[*_`#>]+", "", text)
    return re.sub(r"\s+", " ", text).strip(" -:|=")


_GENERIC_HEADINGS = re.compile(
    r"^(readme|description|about|introduction|overview|project|"
    r"script title|title|setup|setup instructions|installation|requirements|"
    r"how to (run|use)|usage|prerequisites?|output|screenshots?|author|"
    r"table of contents|features|demo|getting started)\b", re.I)


_SETUP_SECTION = re.compile(
    r"^(set ?up|installation|install|requirements?|prerequisites?|dependencies|"
    r"how to (run|use|install)|usage|running|run|output|screenshots?|demo|author|authors?\(s\)|"
    r"contributors?|disclaimers?|license|configuration|steps|instructions)\b", re.I)
_PLACEHOLDER = re.compile(
    r"package/script|short description of|write script title|add your|"
    r"lorem ipsum|insert .* here", re.I)


_CODEISH = re.compile(r"://|[={};]|\(\)|^ex:|^/|\binstall python\b|\bdownload it from\b|"
                      r"github profile|api_?key|\.ipynb\b|\.py\b|^[\w' ]{1,25}\s?:\s|^it imports\b|"
                      r"use only!|will be displayed below|^this will start|^keys from", re.I)
# Sentences that are instructions rather than a description of the script.
_INSTRUCTION = re.compile(
    r"^(run|execute|first|then|now|next|open|enter|click|replace|install|make sure|note|"
    r"you (will|can|need|have|must|should)|to (run|use|install)|in order to|after|before|"
    r"once|clone|download|navigate|type|copy|paste|save|create a|go to|set up|setup|"
    r"user\b|output|example|please|tested (in|on|with)|to begin|here (are|is)|the code (above|below)|"
    r"this user guide|this script was simple|i didn'?t|webdriver from|the output of|"
    r"this project uses the following|it is basically a technique|it will frist)\b", re.I)


def docstring_summary(source: str) -> str:
    """First sentence of the module docstring or of the leading comment block."""
    text = ""
    try:
        text = ast.get_docstring(_parse(source)) or ""
    except (SyntaxError, ValueError):
        pass
    if not text:
        comments = []
        for line in source.splitlines():
            line = line.strip()
            if line.startswith("#!") or line.startswith("# -*-"):
                continue
            if line.startswith("#"):
                comments.append(line.lstrip("# ").strip())
            elif line and comments:
                break
            elif line:
                break
        text = " ".join(comments)
    text = re.sub(r"\s+", " ", text).strip()
    if (len(text.split()) < 5 or _CODEISH.search(text) or _INSTRUCTION.match(text)
            or re.search(r"\bpip3? install\b", text)):
        return ""
    first = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    return first[:200]


def display_name(folder_name: str) -> str:
    """``Hangman-GUI`` -> ``Hangman GUI``."""
    return folder_name.replace("-", " ").replace("_", " ").strip()


def parse_readme(path: Path) -> Dict[str, str]:
    """Return ``name`` (first meaningful heading) and ``description``."""
    try:
        raw_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {}
    lines = re.sub(r"<!--.*?-->", "", raw_text, flags=re.S).splitlines()
    name = ""
    desc = ""
    in_code = False
    skip_section = False
    for raw in lines:
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line:
            continue
        heading = re.match(r"^#{1,6}\s*(.+)$", line)
        if heading:
            text = _clean(heading.group(1))
            skip_section = bool(_SETUP_SECTION.match(text))
            if (not name and text and not _GENERIC_HEADINGS.match(text)
                    and not _PLACEHOLDER.search(text)):
                name = text
            continue
        if skip_section:
            continue
        if re.match(r"^(=+|-+|\|.*|!\[.*|<img.*|\[!\[.*|[-*+]\s*\[.*\]\(.*\)\s*)$", line):
            continue  # setext underline, tables, badges, image-only lines
        text = re.sub(r"^(short |brief )?(description|about|overview|summary)\s*[:\-]\s*", "",
                      _clean(line), flags=re.I)
        if (len(text) < 25 or _GENERIC_HEADINGS.match(text) or _PLACEHOLDER.search(text)
                or text.isupper() or re.match(r"^(\d+[.)]|step \d)", text, re.I)
                or re.search(r"\b(pip3? install|install (these|the|all)|clone (this|the) repo)", text, re.I)
                or text.lower().startswith(
                    ("pip ", "python ", "$ ", "git clone", "cd ", "http", "source ", "user guide"))
                or re.search(r"\b(venv|virtualenv)\b.*\bactivate\b|\bactivate\b.*\bvenv\b", text)
                or _CODEISH.search(text) or _INSTRUCTION.match(text) or len(text.split()) < 5):
            continue
        desc = text
        break
    if len(desc) > 200:
        cut = desc[:200]
        end = max(cut.rfind(". "), cut.rfind("! "))
        desc = cut[:end + 1] if end > 80 else cut.rsplit(" ", 1)[0] + "…"
    if len(name) > 70:
        name = ""
    return {"name": name, "description": desc}


# ----------------------------------------------------------------- python


def _python_files(folder: Path, max_depth: int = 2) -> List[Path]:
    found = []
    base_depth = len(folder.parts)
    for root, dirs, files in os.walk(folder):
        depth = len(Path(root).parts) - base_depth
        dirs[:] = sorted(d for d in dirs if d.lower() not in _IGNORED_DIRS
                         and not d.startswith("."))
        if depth >= max_depth:
            dirs[:] = []
        for f in sorted(files):
            if f.endswith(".py"):
                found.append(Path(root) / f)
    return found


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _parse(source: str) -> ast.AST:
    """``ast.parse`` without the SyntaxWarnings that old scripts trigger."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return ast.parse(source)


def imports_of(source: str) -> Set[str]:
    """Top-level module names imported by ``source`` (AST, regex fallback)."""
    names: Set[str] = set()
    try:
        tree = _parse(source)
    except (SyntaxError, ValueError):
        for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z_]\w*)", source, re.M):
            names.add(m.group(1))
        return names
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                names.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module.split(".")[0])
    return names


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def choose_entry(folder: Path, files: List[Path]) -> Optional[Path]:
    """Pick the file a user most likely runs."""
    if not files:
        return None
    top = [f for f in files if f.parent == folder]
    pool = top or files
    by_name = {f.name.lower(): f for f in pool}
    if (folder / "manage.py").exists():
        return folder / "manage.py"
    for name in _PREFERRED:
        if name in by_name:
            return by_name[name]
    slug = _norm(folder.name)
    for f in pool:  # a file named like its folder
        stem = _norm(f.stem)
        if stem and (stem == slug or (len(stem) > 3 and (stem in slug or slug in stem))):
            return f
    candidates = [f for f in pool if not _NON_ENTRY.match(f.name)] or pool
    if len(candidates) == 1:
        return candidates[0]
    with_main = [f for f in candidates if "__main__" in _read(f)]
    if len(with_main) == 1:
        return with_main[0]
    # Otherwise: the largest candidate, which is usually the program itself.
    return max(with_main or candidates, key=lambda f: (f.stat().st_size, f.name))


def find_requirements(folder: Path) -> Optional[Path]:
    for depth_glob in ("*", "*/*"):
        hits = sorted(p for p in folder.glob(depth_glob)
                      if p.is_file() and _REQ.match(p.name))
        if hits:
            plain = [p for p in hits if p.name.lower() == "requirements.txt"]
            return (plain or hits)[0]
    return None


def _local_modules(folder: Path, files: Iterable[Path]) -> Set[str]:
    local = {f.stem for f in files}
    for p in folder.rglob("*"):
        if p.is_dir():
            local.add(p.name)
    return local


# ------------------------------------------------------------------ main


def describe(folder: Path, root: Path) -> Dict[str, object]:
    """Build the registry record for one script folder."""
    category = folder.parent.name
    slug = folder.name
    meta: Dict[str, object] = {}
    meta_path = folder / META_FILE
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise ValueError(f"{meta_path}: invalid JSON ({exc})") from exc

    readme = find_readme(folder)
    info = parse_readme(readme) if readme else {}
    files = _python_files(folder)
    notebooks = sorted(folder.glob("*.ipynb")) + \
        sorted(folder.glob("*/*.ipynb"))

    kind = "script"
    entry: Optional[Path]
    if meta.get("entry"):
        entry = folder / str(meta["entry"])
    else:
        entry = choose_entry(folder, files)
    if entry is None and notebooks:
        entry, kind = notebooks[0], "notebook"
    elif entry is not None and entry.name == "manage.py":
        kind = "django"
    elif entry is not None and entry.suffix == ".ipynb":
        kind = "notebook"

    source = "\n".join(_read(f) for f in files)
    imported = imports_of(source)
    for nb in notebooks:
        try:
            cells = json.loads(_read(nb)).get("cells", [])
            for c in cells:
                if c.get("cell_type") == "code":
                    imported |= imports_of("".join(c.get("source", [])))
        except ValueError:
            pass
    third_party = sorted(
        m for m in imported - stdlib_modules() - _local_modules(folder, files) if m)
    if kind == "script" and imported & WEB_MODULES and entry is not None:
        kind = "web"

    tags = set(meta.get("tags", []) or [])
    if imported & GUI_MODULES:
        tags.add("gui")
    if imported & WEB_MODULES:
        tags.add("web")
    if kind == "notebook" or notebooks:
        tags.add("notebook")
    if "argparse" in imported or "click" in imported or "typer" in imported:
        tags.add("cli-args")
    if re.search(r"\binput\s*\(", source):
        tags.add("interactive")

    req = find_requirements(folder)
    def rel(p): return p.relative_to(folder).as_posix() if p else None  # noqa: E731
    return {
        "slug": slug,
        "category": category,
        "name": str(meta.get("name") or display_name(slug)),
        "description": str(meta.get("description") or info.get("description")
                           or (docstring_summary(_read(entry)) if entry and entry.suffix == ".py" else "")),
        "path": folder.relative_to(root).as_posix(),
        "entry": rel(entry),
        "kind": kind,
        "args": list(meta.get("args", []) or []),
        "requirements": rel(req),
        "packages": [PIP_NAMES.get(m, m) for m in third_party],
        "readme": rel(readme),
        "tags": sorted(tags),
    }


def discover(root: Path, categories: Iterable[str]) -> List[Dict[str, object]]:
    """Describe every ``<Category>/<Script-Name>`` folder under ``root``."""
    records = []
    for cat in categories:
        cat_dir = root / cat
        if not cat_dir.is_dir():
            continue
        for folder in sorted((p for p in cat_dir.iterdir()
                              if p.is_dir() and not p.name.startswith(".")),
                             key=lambda p: p.name.lower()):
            records.append(describe(folder, root))
    return records
