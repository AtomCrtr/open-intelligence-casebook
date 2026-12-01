"""Check the publication manifest and SVG files in a Git checkout."""

import csv
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path, PurePosixPath, PureWindowsPath


MANIFEST = Path("publication/public-manifest.csv")
MANIFEST_FIELDS = ["path", "class", "publication_rule"]
SVG_TAG = "{http://www.w3.org/2000/svg}svg"


def read_manifest(root: Path) -> set[str]:
    with (root / MANIFEST).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != MANIFEST_FIELDS:
            raise ValueError(f"{MANIFEST}: colonnes attendues {MANIFEST_FIELDS}")
        rows = list(reader)
    if any(None in row or not all(row.values()) for row in rows):
        raise ValueError(f"{MANIFEST}: ligne incomplète ou excédentaire")

    occurrences = Counter(row["path"] for row in rows)
    repeated = sorted(path for path, count in occurrences.items() if count > 1)
    if repeated:
        raise ValueError(f"{MANIFEST}: entrées répétées {repeated}")
    for path in occurrences:
        relative = PurePosixPath(path)
        if (
            not relative.parts
            or relative.is_absolute()
            or relative.as_posix() != path
            or ".." in relative.parts
            or PureWindowsPath(path).drive
            or "\\" in path
        ):
            raise ValueError(f"{MANIFEST}: chemin relatif invalide {path!r}")
    return set(occurrences)


def validate_svgs(root: Path, declared: set[str]) -> int:
    figures = sorted(path for path in declared if path.endswith(".svg"))
    for path in figures:
        try:
            if ET.parse(root / path).getroot().tag != SVG_TAG:
                raise ValueError("élément racine SVG attendu")
        except (OSError, ET.ParseError, ValueError) as error:
            raise ValueError(f"SVG invalide {path} : {error}") from error
    return len(figures)


def check_inventory() -> None:
    root = Path(subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).rstrip("\n"))
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8")
    tracked = set(files.split("\0")) - {""}

    declared = read_manifest(root)
    discrepancies = {
        "Fichiers versionnés absents du manifeste": tracked - declared,
        "Entrées du manifeste sans fichier versionné": declared - tracked,
    }
    problems = [f"{label} : {', '.join(sorted(paths))}" for label, paths in discrepancies.items() if paths]
    if problems:
        raise ValueError("\n".join(problems))

    figure_count = validate_svgs(root, declared)
    print(f"Inventaire valide : {len(declared)} fichiers versionnés, {figure_count} SVG.")


if __name__ == "__main__":
    try:
        check_inventory()
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
