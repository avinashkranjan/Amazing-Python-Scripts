"""Command line: ``aps`` (also ``amazing-scripts`` / ``python -m amazing_scripts``).

    aps                         interactive menu
    aps list [-c CATEGORY]      list scripts
    aps categories              list categories with counts
    aps search WORDS...         search by name, description and tags
    aps info SCRIPT             details of one script
    aps readme SCRIPT           print its README
    aps run SCRIPT [--venv|--install] [-- ARGS...]
    aps fetch SCRIPT            download one script without cloning the repo
    aps random [-c CATEGORY]    pick a random script
    aps path SCRIPT             print its folder (cd "$(aps path X)")

SCRIPT is ``Category/Name`` or just ``Name`` (any case; spaces or dashes).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional, Sequence

from . import __version__
from .catalog import Catalog, Script, ScriptNotFound
from .categories import CATEGORIES, get_category


def _category(value: str) -> str:
    try:
        return get_category(value).key
    except KeyError:
        raise argparse.ArgumentTypeError(
            f"unknown category {value!r}; choose from: {', '.join(CATEGORIES)}")


def _print_table(scripts: Sequence[Script], show_category: bool = True) -> None:
    if not scripts:
        print("No scripts found.", file=sys.stderr)
        return
    width = max(len(s.id if show_category else s.slug) for s in scripts)
    for s in scripts:
        ident = s.id if show_category else s.slug
        desc = s.description if len(
            s.description) <= 80 else s.description[:79] + "…"
        print(f"{ident:<{width}}  {desc}")


def _as_json(scripts: Sequence[Script]) -> None:
    json.dump([s.to_dict() for s in scripts],
              sys.stdout, indent=2, ensure_ascii=False)
    print()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="aps", description="Browse, search and run Amazing Python Scripts.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Run `aps` with no arguments for the interactive menu.")
    p.add_argument("-V", "--version", action="version",
                   version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", metavar="COMMAND")

    sub.add_parser("menu", help="interactive menu (default)")

    ls = sub.add_parser("list", help="list scripts")
    ls.add_argument("-c", "--category", type=_category)
    ls.add_argument("--json", action="store_true",
                    help="machine-readable output")

    sub.add_parser("categories", help="list categories with script counts")

    se = sub.add_parser("search", help="search scripts")
    se.add_argument("query", nargs="+")
    se.add_argument("-c", "--category", type=_category)
    se.add_argument("-n", "--limit", type=int, default=25)
    se.add_argument("--json", action="store_true")

    for name, text in (("info", "show details of a script"), ("readme", "print a script's README"),
                       ("path", "print a script's folder"), ("fetch", "download one script")):
        sp = sub.add_parser(name, help=text)
        sp.add_argument("script")
        if name == "info":
            sp.add_argument("--json", action="store_true")

    rn = sub.add_parser("run", help="run a script", usage="aps run SCRIPT [options] [-- ARGS...]",
                        description="Run a script. Put the script's own arguments after `--`, "
                                    "e.g. `aps run Password-Generator -- --length 20`.")
    rn.add_argument("script")
    group = rn.add_mutually_exclusive_group()
    group.add_argument("--venv", action="store_true",
                       help="use a private virtual environment with the script's dependencies")
    group.add_argument("--install", action="store_true",
                       help="pip install the dependencies into the current environment first")
    rn.add_argument(
        "--python", help="Python interpreter to use (default: this one)")
    rn.add_argument("--dry-run", action="store_true",
                    help="print the command without fetching, installing, or running anything")

    rd = sub.add_parser("random", help="pick a random script")
    rd.add_argument("-c", "--category", type=_category)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Everything after the first `--` belongs to the script being run.
    script_args: List[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, script_args = argv[:i], argv[i + 1:]
    args = build_parser().parse_args(argv)
    args.args = script_args
    try:
        return _dispatch(args)
    except BrokenPipeError:  # e.g. `aps list | head`
        import os
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0


def _dispatch(args: argparse.Namespace) -> int:
    catalog = Catalog.load()

    if args.cmd in (None, "menu"):
        from .menu import Menu
        return Menu(catalog).start()

    try:
        if args.cmd == "list":
            scripts = catalog.in_category(
                args.category) if args.category else list(catalog)
            _as_json(scripts) if args.json else _print_table(
                scripts, not args.category)
        elif args.cmd == "categories":
            for c in catalog.categories():
                print(f"{c.key:<18} {catalog.count(c.key):>4}  {c.description}")
        elif args.cmd == "search":
            hits = catalog.search(" ".join(args.query),
                                  args.category, args.limit)
            _as_json(hits) if args.json else _print_table(hits)
        elif args.cmd == "random":
            s = catalog.random(args.category)
            print(f"{s.id}  {s.description}")
        else:
            s = catalog.get(args.script)
            return _single(args, s)
    except ScriptNotFound as exc:
        print(f"aps: {exc}", file=sys.stderr)
        return 2
    return 0


def _single(args: argparse.Namespace, s: Script) -> int:
    from . import runner
    if args.cmd == "info":
        if args.json:
            json.dump(s.to_dict(), sys.stdout, indent=2, ensure_ascii=False)
            print()
            return 0
        print(f"{s.name}  ({s.category_info.title})")
        if s.description:
            print(f"  {s.description}")
        print(f"  folder       {s.path}")
        print(f"  entry        {s.entry} ({s.kind})")
        print(f"  requirements {s.requirements or '-'}")
        print(
            f"  packages     {', '.join(s.packages) or 'standard library only'}")
        print(f"  tags         {', '.join(s.tags) or '-'}")
        print(f"  link         {s.url}")
        print(f"\n  run it:  aps run {s.id}" +
              ("  --venv" if s.packages else ""))
    elif args.cmd == "path":
        print(runner.locate(s, auto_fetch=False))
    elif args.cmd == "fetch":
        print(runner.fetch(s))
    elif args.cmd == "readme":
        if not s.readme:
            print(f"aps: {s.id} has no README", file=sys.stderr)
            return 1
        print((runner.locate(s) / s.readme).read_text(encoding="utf-8", errors="ignore"))
    elif args.cmd == "run":
        return runner.run(s, args.args, venv=args.venv, install_deps=args.install,
                          python=args.python, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
