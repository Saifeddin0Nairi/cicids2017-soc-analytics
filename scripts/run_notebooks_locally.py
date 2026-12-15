"""Run the project notebooks outside Google Colab, without editing them.

The notebooks were written for Colab: they mount Google Drive and read
`/content/drive/MyDrive/Data Analytics/cicids_project/Copy of cicids_clean.csv`.
This script executes a temporary copy of each notebook in which only those
Colab-specific lines are swapped for local paths. The analysis code itself is
left untouched, and all outputs (executed notebooks, exported CSVs) go to
`outputs/`, so the committed notebooks and dashboard data are never overwritten.

Usage (from the repository root):
    python scripts/run_notebooks_locally.py                  # both notebooks
    python scripts/run_notebooks_locally.py --data path/to/cicids_clean.csv
    python scripts/run_notebooks_locally.py --only 01

Needs about 8 GB of free RAM: the notebooks load the full 2.5 M-row file.
"""
import argparse
import pathlib
import time

import nbformat
from nbclient import NotebookClient

ROOT = pathlib.Path(__file__).resolve().parents[1]
DRIVE_DIR = "/content/drive/MyDrive/Data Analytics/cicids_project"
DRIVE_CSV = f"{DRIVE_DIR}/Copy of cicids_clean.csv"


def run(nb_path: pathlib.Path, data: pathlib.Path, out_dir: pathlib.Path) -> int:
    nb = nbformat.read(nb_path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        if "google.colab" in cell.source:
            cell.source = "# [local run] Google Drive mount skipped\n"
        elif "/content/drive" in cell.source:
            cell.source = (cell.source
                           .replace(DRIVE_CSV, data.as_posix())
                           .replace(DRIVE_DIR, out_dir.as_posix()))
    start = time.time()
    NotebookClient(nb, timeout=3600, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": str(out_dir)}}).execute()
    errors = [(i, o["ename"], o["evalue"])
              for i, c in enumerate(nb.cells) if c.cell_type == "code"
              for o in c.get("outputs", []) if o.get("output_type") == "error"]
    nbformat.write(nb, out_dir / f"{nb_path.stem}_executed.ipynb")
    print(f"{nb_path.name}: {time.time() - start:.0f}s, {len(errors)} error(s)")
    for e in errors:
        print("   cell", *e)
    return len(errors)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=pathlib.Path, default=ROOT / "data" / "cicids_clean.csv")
    ap.add_argument("--only", help="run only notebooks whose name starts with this prefix")
    args = ap.parse_args()
    if not args.data.exists():
        raise SystemExit(f"Dataset not found: {args.data}  (see data/README.md)")
    out_dir = ROOT / "outputs"
    out_dir.mkdir(exist_ok=True)
    failures = 0
    for nb_path in sorted((ROOT / "notebooks").glob("*.ipynb")):
        if args.only and not nb_path.name.startswith(args.only):
            continue
        failures += run(nb_path, args.data.resolve(), out_dir)
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
