"""Amazing Python Scripts as a library: browse, search and run 700+ scripts.

Quick start::

    from amazing_scripts import Catalog, run

    catalog = Catalog.load()
    for script in catalog.search("pdf merge", limit=3):
        print(script.id, "-", script.description)

    run(catalog.get("PDF-Merger"), venv=True)

Or from a terminal: ``aps`` (interactive menu), ``aps search pdf``,
``aps run Games/Hangman-GUI``.
"""

__version__ = "2.0.0"

from .catalog import Catalog, Script, ScriptNotFound, find_repo_root  # noqa: E402
from .categories import CATEGORIES, Category  # noqa: E402
from .runner import fetch, run  # noqa: E402

__all__ = ["Catalog", "Script", "ScriptNotFound", "Category", "CATEGORIES",
           "find_repo_root", "fetch", "run", "__version__"]
