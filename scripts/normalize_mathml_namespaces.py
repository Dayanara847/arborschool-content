from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.utils.mathml_normalization import normalize_mathml_namespace_prefixes


def iter_qti_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for pattern in ("**/question.xml", "**/question_validated.xml"):
        files.extend(root.glob(pattern))
    return sorted({path for path in files if path.is_file()})


def normalize_tree(root: Path, dry_run: bool) -> tuple[int, int]:
    scanned = 0
    changed = 0

    for path in iter_qti_files(root):
        scanned += 1
        original = path.read_text(encoding="utf-8")
        normalized = normalize_mathml_namespace_prefixes(original)
        if normalized == original:
            continue
        changed += 1
        if not dry_run:
            path.write_text(normalized, encoding="utf-8")

    return scanned, changed


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Normalize prefixed MathML namespaces in stored QTI XML files.",
    )
    parser.add_argument(
        "root",
        nargs="?",
        default="app/data/pruebas",
        help="Root directory to scan. Defaults to app/data/pruebas.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report how many files would change without rewriting them.",
    )
    args = parser.parse_args()

    root = Path(args.root)
    scanned, changed = normalize_tree(root, dry_run=args.dry_run)
    mode = "would update" if args.dry_run else "updated"
    print(f"Scanned {scanned} files under {root}")
    print(f"{mode.capitalize()} {changed} files")


if __name__ == "__main__":
    main()
