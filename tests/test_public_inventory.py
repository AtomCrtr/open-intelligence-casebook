import subprocess
import sys
from pathlib import Path


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check_public_inventory.py"
MANIFEST = "publication/public-manifest.csv"


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def inventory(root):
    return subprocess.run(
        [sys.executable, str(CHECK)],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )


def test_inventory_uses_git_and_validates_tracked_svg(tmp_path):
    git(tmp_path, "init")
    (tmp_path / "publication").mkdir()
    (tmp_path / MANIFEST).write_text(
        "path,class,publication_rule\n"
        "figure.svg,branding,public_original_content\n"
        f"{MANIFEST},publication_control,public_original_content\n",
        encoding="utf-8",
    )
    figure = tmp_path / "figure.svg"
    figure.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
    (tmp_path / "notes-locales.txt").write_text("Brouillon", encoding="utf-8")
    git(tmp_path, "add", MANIFEST, figure.name)

    result = inventory(tmp_path)
    assert result.returncode == 0, result.stderr
    assert "1 SVG" in result.stdout

    figure.write_text("<svg>", encoding="utf-8")
    result = inventory(tmp_path)
    assert result.returncode == 1
    assert "figure.svg" in result.stderr and "SVG" in result.stderr

    git(tmp_path, "add", "notes-locales.txt")
    result = inventory(tmp_path)
    assert result.returncode == 1
    assert "Fichiers versionnés absents du manifeste" in result.stderr
    assert "notes-locales.txt" in result.stderr
