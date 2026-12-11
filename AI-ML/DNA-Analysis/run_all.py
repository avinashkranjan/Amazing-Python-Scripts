"""Run every *_analysis.py script on data/genome_data.txt, one after another.

Reports are written to reports/<category>/report.md. See README.md for how
to export your raw data and where to put it.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENOME = HERE / "data" / "genome_data.txt"


def main() -> int:
    if not GENOME.is_file():
        print(f"Put your raw DNA export at {GENOME.relative_to(HERE)} first (see README.md).")
        return 1
    scripts = sorted(HERE.glob("*_analysis.py"))
    failed = []
    for script in scripts:
        print(f"\n=== {script.stem} ===")
        if subprocess.run([sys.executable, str(script)], cwd=HERE).returncode != 0:
            failed.append(script.name)
    print(f"\nDone: {len(scripts) - len(failed)} of {len(scripts)} analyses finished. "
          f"Reports are in {HERE / 'reports'}")
    if failed:
        print("Failed:", ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
