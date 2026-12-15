"""Install a script's dependencies and run it.

Three ways to handle dependencies:

* default: run with the current Python and install nothing;
* ``install=True``: ``pip install`` into the current environment;
* ``venv=True``: a private virtual environment per script, kept in the
  cache folder, so that scripts with clashing requirements never collide.

When a script has no ``requirements.txt``, the packages inferred from its
imports are used instead, and the user is told that they were inferred.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import venv as _venv
from pathlib import Path
from typing import Callable, List, Optional, Sequence

from .catalog import REPO_URL, Script, find_repo_root

ENV_CACHE = "APS_CACHE"


def cache_dir() -> Path:
    """Where venvs and fetched scripts are kept (``$APS_CACHE`` overrides)."""
    if os.environ.get(ENV_CACHE):
        return Path(os.environ[ENV_CACHE]).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA",
                    Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / "amazing-python-scripts"


def _say(msg: str) -> None:
    print(f"[aps] {msg}", file=sys.stderr)


# ------------------------------------------------------------------ fetch


def fetch(script: Script, log: Callable[[str], None] = _say) -> Path:
    """Download one script folder (git sparse checkout) into the cache."""
    if not shutil.which("git"):
        raise RuntimeError(
            "`git` is required to fetch scripts. Install git or clone the repo.")
    repo = cache_dir() / "repo"
    if not (repo / ".git").is_dir():
        repo.parent.mkdir(parents=True, exist_ok=True)
        log(f"Cloning a sparse copy of {REPO_URL} into {repo} ...")
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                        REPO_URL, str(repo)], check=True)
    log(f"Fetching {script.path} ...")
    subprocess.run(["git", "-C", str(repo), "sparse-checkout",
                   "add", script.path], check=True)
    return repo / script.path


def locate(script: Script, auto_fetch: bool = True,
           log: Callable[[str], None] = _say) -> Path:
    """Folder of ``script`` on disk, fetching it if it is not there yet."""
    root = find_repo_root()
    if root and (root / script.path).is_dir():
        return root / script.path
    if not auto_fetch:
        raise FileNotFoundError(
            f"{script.path} is not on disk; run `aps fetch {script.id}`.")
    return fetch(script, log)


# ------------------------------------------------------------ dependencies


def dependency_spec(script: Script, folder: Path) -> tuple:
    """Return ``(pip_args, inferred)`` for installing ``script``'s dependencies."""
    if script.requirements and (folder / script.requirements).is_file():
        return ["-r", str(folder / script.requirements)], False
    pkgs = list(script.packages)
    if script.kind == "notebook" and "notebook" not in pkgs:
        pkgs.append("notebook")
    return pkgs, True


def _venv_python(env: Path) -> Path:
    return env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def ensure_venv(script: Script, folder: Path, log: Callable[[str], None] = _say) -> Path:
    """Create (once) the script's private venv, install its dependencies,
    and return the venv's Python."""
    env = cache_dir() / "venvs" / script.id.replace("/", "__")
    py = _venv_python(env)
    if not py.exists():
        log(f"Creating a virtual environment in {env}")
        _venv.EnvBuilder(with_pip=True, clear=True).create(env)
    pip_args, inferred = dependency_spec(script, folder)
    stamp_src = " ".join(pip_args)
    if script.requirements and (folder / script.requirements).is_file():
        stamp_src += (folder / script.requirements).read_text(errors="ignore")
    stamp = hashlib.sha256(stamp_src.encode()).hexdigest()
    marker = env / ".aps-installed"
    if pip_args and (not marker.exists() or marker.read_text() != stamp):
        install(pip_args, inferred, str(py), log)
        marker.write_text(stamp)
    return py


def install(pip_args: Sequence[str], inferred: bool, python: str = sys.executable,
            log: Callable[[str], None] = _say) -> None:
    if not pip_args:
        log("No dependencies to install.")
        return
    if inferred:
        log("No requirements.txt; installing packages inferred from the imports: "
            + " ".join(pip_args))
    subprocess.run([python, "-m", "pip", "install", "--disable-pip-version-check",
                    *pip_args], check=True)


# -------------------------------------------------------------------- run


def command_for(script: Script, folder: Path, python: str,
                args: Sequence[str] = ()) -> List[str]:
    """The command line that runs ``script``."""
    if not script.entry:
        raise RuntimeError(f"{script.id} has no runnable file.")
    entry = folder / script.entry
    args = list(args) or list(script.args)
    if script.kind == "notebook":
        return [python, "-m", "notebook", str(entry), *args]
    if script.kind == "django" and not args:
        args = ["runserver"]
    return [python, str(entry), *args]


def run(script: Script, args: Sequence[str] = (), *, venv: bool = False,
        install_deps: bool = False, python: Optional[str] = None,
        dry_run: bool = False, log: Callable[[str], None] = _say) -> int:
    """Run ``script`` and return its exit code.

    The working directory is the folder of the entry file, so scripts that
    open files next to themselves keep working. A dry run only prints the
    command, using the expected cache path if the script is unavailable locally.
    """
    if dry_run:
        try:
            folder = locate(script, auto_fetch=False, log=log)
        except FileNotFoundError:
            folder = cache_dir() / "repo" / script.path
    else:
        folder = locate(script, log=log)
    py = python or sys.executable
    if venv:
        py = str(ensure_venv(script, folder, log)
                 ) if not dry_run else "<venv-python>"
    elif install_deps and not dry_run:
        install(*dependency_spec(script, folder), python=py, log=log)
    cmd = command_for(script, folder, py, args)
    cwd = (folder / script.entry).parent if script.entry else folder
    if dry_run:
        print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
        return 0
    log(f"Running {script.id}  ({script.entry})")
    try:
        return subprocess.call(cmd, cwd=str(cwd))
    except KeyboardInterrupt:
        return 130
