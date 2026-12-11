"""Interactive, menu-driven browser for the scripts (issue #831).

Standard library only. Navigation:

    number   open an item          n / p   next / previous page
    /text    search                 b       back
    r        random script          q       quit
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from typing import Callable, List, Optional, Sequence

from .catalog import Catalog, Script
from .runner import locate, run

PAGE = 15


# ------------------------------------------------------------------ output


def _color_ok() -> bool:
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _color_ok() else text


def bold(t): return _c("1", t)        # noqa: E731
def dim(t): return _c("2", t)         # noqa: E731
def cyan(t): return _c("36", t)       # noqa: E731
def green(t): return _c("32", t)      # noqa: E731
def yellow(t): return _c("33", t)     # noqa: E731


def _width() -> int:
    return max(60, min(shutil.get_terminal_size((100, 24)).columns, 120))


def _header(title: str, subtitle: str = "") -> None:
    w = _width()
    print()
    print(cyan("─" * w))
    print(bold(f" {title}") + (dim(f"  ·  {subtitle}") if subtitle else ""))
    print(cyan("─" * w))


def _short(text: str, n: int) -> str:
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


class _Quit(Exception):
    pass


class Menu:
    """The interactive menu. ``input_fn``/``output`` are injectable for tests."""

    def __init__(self, catalog: Catalog, input_fn: Callable[[str], str] = input):
        self.catalog = catalog
        self._input = input_fn

    # -------------------------------------------------------------- input
    def ask(self, prompt: str = "") -> str:
        try:
            answer = self._input(green(f"{prompt}› ")).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            raise _Quit
        if answer.lower() in {"q", "quit", "exit"}:
            raise _Quit
        return answer

    # ------------------------------------------------------------ screens
    def start(self) -> int:
        try:
            self.home()
        except _Quit:
            print(dim("Bye! Star the repo if it helped: "
                      "https://github.com/avinashkranjan/Amazing-Python-Scripts"))
        return 0

    def home(self) -> None:
        cats = self.catalog.categories()
        while True:
            _header("Amazing Python Scripts",
                    f"{len(self.catalog)} scripts in {len(cats)} categories")
            for i, c in enumerate(cats, 1):
                count = self.catalog.count(c.key)
                print(f" {yellow(f'{i:>2}')}  {bold(c.title):<34} {dim(f'({count})'):>8}"
                      f"  {dim(_short(c.description, _width() - 52))}")
            print(dim("\n  /text search   r random   q quit"))
            choice = self.ask()
            if choice.startswith("/") or (choice and not choice.isdigit() and len(choice) > 1):
                self.listing(f"Search: {choice.lstrip('/')}",
                             self.catalog.search(choice.lstrip("/")))
            elif choice.lower() == "r":
                self.detail(self.catalog.random())
            elif choice.isdigit() and 1 <= int(choice) <= len(cats):
                c = cats[int(choice) - 1]
                self.listing(c.title, self.catalog.in_category(c.key), c.key)

    def listing(self, title: str, scripts: Sequence[Script],
                category: Optional[str] = None) -> None:
        page = 0
        while True:
            pages = max(1, -(-len(scripts) // PAGE))
            page = min(page, pages - 1)
            _header(title, f"{len(scripts)} scripts · page {page + 1}/{pages}")
            if not scripts:
                print(dim("  Nothing found. Try fewer or different words."))
            start = page * PAGE
            for i, s in enumerate(scripts[start:start + PAGE], start + 1):
                where = "" if category else dim(f"[{s.category}] ")
                tags = dim(
                    " " + " ".join(f"#{t}" for t in s.tags if t in {"gui", "notebook", "web"}))
                print(f" {yellow(f'{i:>3}')}  {bold(s.name)}{tags}")
                if s.description:
                    print(
                        f"       {where}{dim(_short(s.description, _width() - 8))}")
            print(
                dim("\n  number open   n/p page   /text search   r random   b back   q quit"))
            choice = self.ask()
            low = choice.lower()
            if low == "b":
                return
            elif low == "n":
                page = (page + 1) % pages
            elif low == "p":
                page = (page - 1) % pages
            elif low == "r" and scripts:
                self.detail(self.catalog.random(category))
            elif choice.startswith("/"):
                self.listing(f"Search: {choice[1:]}", self.catalog.search(
                    choice[1:], category))
            elif choice.isdigit() and 1 <= int(choice) <= len(scripts):
                self.detail(scripts[int(choice) - 1])

    def detail(self, s: Script) -> None:
        while True:
            _header(s.name, s.category_info.title)
            w = _width() - 4
            if s.description:
                print(textwrap.fill(s.description, w,
                      initial_indent="  ", subsequent_indent="  "))
                print()
            rows = [("Folder", s.path), ("Runs", f"{s.entry}  ({s.kind})"),
                    ("Needs", s.requirements or (", ".join(s.packages) + dim("  (inferred)")
                                                 if s.packages else "standard library only")),
                    ("Tags", ", ".join(s.tags) or "-"), ("Link", s.url)]
            for k, v in rows:
                print(f"  {dim(f'{k:<7}')} {v}")
            print()
            print(
                f"  {yellow('1')} Run        {yellow('2')} Run in its own venv (installs dependencies)")
            print(f"  {yellow('3')} Run with arguments   {yellow('4')} Read README   "
                  f"{yellow('5')} Open folder")
            print(dim("  b back   q quit"))
            choice = self.ask()
            if choice.lower() == "b":
                return
            if choice in {"1", "2", "3"}:
                args: List[str] = []
                if choice == "3":
                    import shlex
                    args = shlex.split(self.ask("arguments "))
                code = run(s, args, venv=(choice == "2"))
                print(
                    dim(f"\n[exit code {code}] Press Enter to return to the menu."))
                self.ask()
            elif choice == "4":
                self.show_readme(s)
            elif choice == "5":
                self.open_folder(s)

    # ------------------------------------------------------------ helpers
    def show_readme(self, s: Script) -> None:
        if not s.readme:
            print(yellow("  This script has no README."))
            return
        text = (locate(s) / s.readme).read_text(encoding="utf-8", errors="ignore")
        pager = shutil.which("less") if sys.stdout.isatty() else None
        if pager:
            subprocess.run([pager, "-R"], input=text.encode())
        else:
            print(text)
            self.ask("Enter to continue ")

    def open_folder(self, s: Script) -> None:
        folder = locate(s)
        opener = {"darwin": ["open"], "win32": ["explorer"]}.get(sys.platform, [
                                                                 "xdg-open"])
        try:
            subprocess.Popen([*opener, str(folder)])
        except OSError:
            print(f"  {folder}")


def main(catalog: Optional[Catalog] = None) -> int:
    return Menu(catalog or Catalog.load()).start()
