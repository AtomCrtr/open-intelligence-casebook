import csv
import hashlib
import re
from pathlib import Path

import tools.build_publication as publication_builder
from tools import check_case

ROOT = Path(__file__).resolve().parents[1]
CASE01 = ROOT / "cases" / "case-01-titanium"
CASE02 = ROOT / "cases" / "case-02-portal-kombat"
CASE03 = ROOT / "cases" / "case-03-gnss-interference"


def rows(path: Path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_case2_public_text_preserves_units_and_uncertainty():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    report = (CASE02 / "report.md").read_text(encoding="utf-8")
    sources = (CASE02 / "sources.md").read_text(encoding="utf-8")
    text = readme + report

    assert "371 observations correspondant à 370 domaines distincts" in text
    assert "44 éditions linguistiques" in text
    assert "31 domaines" not in report
    assert "ne peut pas être rejetée" in report
    assert "publient indépendamment" not in report
    assert "S-031" in sources
    assert "api.github.com/repos/VIGINUM-FR" not in sources


def test_public_provenance_exposes_information_lineages():
    case1 = rows(CASE01 / "provenance.csv")
    case2 = rows(CASE02 / "provenance.csv")
    assert len({row["claim_id"] for row in case1}) >= 8
    assert len({row["claim_id"] for row in case2}) >= 8
    assert all(row["information_lineage"] for row in case1 + case2)

    case1_options = {
        row["source_id"]
        for row in case1
        if row["claim_id"] == "C1-PUB-005"
    }
    assert case1_options == {"S-015", "S-016", "S-020"}
    case1_sources = (CASE01 / "sources.md").read_text(encoding="utf-8")
    assert "S-003 — USGS" in case1_sources
    assert "S-004 — règlement" in case1_sources
    assert "S-015 — SEC, IperionX" in case1_sources
    assert "S-016 — Banque européenne d'investissement" in case1_sources
    assert "S-020 — Osaka Titanium" in case1_sources

    shared = {
        row["source_id"]: row["information_lineage"]
        for row in case2
        if row["source_id"] in {"S-016", "S-030"}
    }
    assert shared == {
        "S-016": "DFRLAB-CHECKFIRST-SHARED-STUDY",
        "S-030": "DFRLAB-CHECKFIRST-SHARED-STUDY",
    }
    assert not [row for row in case2 if row["source_id"] == "S-029" and row["claim_id"] != "C2-PUB-008"]


def test_public_manifest_excludes_local_cache_artifacts():
    manifest = (ROOT / "publication" / "public-manifest.csv").read_text(
        encoding="utf-8"
    )
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for cache_name in (".ruff_cache", ".pytest_cache", "__pycache__"):
        assert cache_name not in manifest
        assert cache_name in ignored


def test_manifest_excludes_direct_python_bytecode_cache():
    cache_path = ROOT / ".manifest-test-cache.pyc"
    cache_preexisted = cache_path.exists()
    original_cache = cache_path.read_bytes() if cache_preexisted else None
    control_files = [
        ROOT / "publication" / "checksums.sha256",
        ROOT / "publication" / "public-manifest.csv",
        ROOT / "publication" / "release-checklist.md",
    ]
    originals = {path: path.read_bytes() for path in control_files}

    cache_path.write_bytes(b"bytecode cache fixture")
    try:
        publication_builder.write_publication_files()
        manifest = (ROOT / "publication" / "public-manifest.csv").read_text(
            encoding="utf-8"
        )
        assert cache_path.name not in manifest
    finally:
        if cache_preexisted:
            cache_path.write_bytes(original_cache or b"")
        else:
            cache_path.unlink(missing_ok=True)
        for path, content in originals.items():
            path.write_bytes(content)


def test_checked_in_checksums_match_declared_public_artifacts():
    checksum_file = ROOT / "publication" / "checksums.sha256"
    for line in checksum_file.read_text(encoding="utf-8").splitlines():
        expected, relative_path = line.split("  ", 1)
        actual = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
        assert actual == expected, relative_path


def test_writable_ci_pins_upload_action_and_scopes_token():
    workflow = (ROOT / ".github" / "workflows" / "build-publication.yml").read_text(
        encoding="utf-8"
    )
    build_guide = (ROOT / "BUILD.md").read_text(encoding="utf-8")

    assert "actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f" in workflow
    assert "actions/upload-artifact@v4" not in workflow
    assert workflow.count("GH_TOKEN:") == 2
    assert "weasyprint==68.0" in workflow
    assert "actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1" in workflow
    assert "python-version: '3.12.12'" in workflow
    assert workflow.index("- name: Set up Python") < workflow.index("- name: Install document toolchain")
    assert "weasyprint==68.0" in build_guide
    assert "git add -A" not in workflow
    assert "PYTHONDONTWRITEBYTECODE: \"1\"" in workflow
    assert workflow.index("- name: Build and verify publication") < workflow.index(
        "- name: Verify editorial and provenance contracts"
    )
    commit_section = workflow.split("- name: Commit publication package", 1)[1]
    assert commit_section.index("python tools/build_publication.py") < commit_section.index(
        "git add --update --"
    )
    assert "publication/release-checklist.md" in commit_section
    for case in ("case-01-titanium", "case-02-portal-kombat", "case-03-gnss-interference"):
        assert f"'cases/{case}/figures/*.svg'" in commit_section


def test_changed_timeline_svg_has_no_trailing_whitespace():
    svg = CASE02 / "figures" / "timeline.svg"
    text = svg.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines == [line.rstrip() for line in lines]
    assert text.endswith("\n") and not text.endswith("\n\n")


def test_pdf_artifacts_are_declared_binary_for_git_checks():
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "*.pdf binary" in attributes.splitlines()


def test_readme_does_not_publish_environment_dependent_pdf_page_counts():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert not re.search(r"rapport PDF — \d+ pages", readme)
    assert "cases/case-01-titanium/report.pdf" in readme
    assert "cases/case-02-portal-kombat/report.pdf" in readme


def test_every_case_passes_traceability_checks():
    for case_dir in sorted((ROOT / "cases").iterdir()):
        assert check_case.check_case(case_dir) == [], case_dir.name


def test_case4_traceability_and_sanitization():
    case4 = ROOT / "cases" / "case-04-xz-utils"
    assert (case4 / "citations-ledger.json").exists()
    for path in case4.iterdir():
        if path.suffix.lower() not in {".md", ".csv", ".json"}:
            continue
        text = path.read_text(encoding="utf-8")
        assert "avatars.githubusercontent.com" not in text, path.name
        assert "VERDICT DU TEST DU WORKSPACE" not in text, path.name
    assert len({row["claim_id"] for row in rows(case4 / "provenance.csv")}) >= 8


def test_release_checklist_is_derived_from_executed_checks():
    checklist_path = ROOT / "publication" / "release-checklist.md"
    original = checklist_path.read_bytes()
    try:
        publication_builder.write_release_checklist()
        checklist = checklist_path.read_text(encoding="utf-8")
    finally:
        checklist_path.write_bytes(original)
    automated, human = checklist.split("## Revue humaine de l’édition", 1)
    for case_dir in sorted(p for p in (ROOT / "cases").iterdir() if p.is_dir()):
        assert f"`{case_dir.name}`" in automated
    assert "Case 04 : " in automated
    assert "Consigner la décision de publication" in human
    assert "- [x]" not in human
    assert "TECHNICAL CHECKS: PASS" in checklist
    assert "RELEASE READINESS: PASS" not in checklist
    assert checklist == original.decode("utf-8")


def test_case3_documentary_edition_contract():
    provenance = rows(CASE03 / "provenance.csv")
    assert len({row["claim_id"] for row in provenance}) >= 8
    assert all(row["information_lineage"] for row in provenance)
    assert not (CASE03 / "figures" / "case03_gates.svg").exists()
    report = (CASE03 / "report.md").read_text(encoding="utf-8")
    assert "non destinée à la navigation" in report
    assert "ongoing without interruption" not in report


def test_case5_is_an_exercise_and_ships_no_third_party_file():
    case5 = ROOT / "cases" / "case-05-netsupport"
    allowed = {".md", ".csv", ".svg", ".py", ".pdf"}
    files = [p for p in case5.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    assert not [p.name for p in files if p.suffix not in allowed]
    assert [p.name for p in files if p.suffix == ".pdf"] == ["report.pdf"]
    for name in ("README.md", "report.md"):
        assert "exercice" in (case5 / name).read_text(encoding="utf-8").lower()
    events = [row["evenement"] for row in rows(case5 / "data" / "chronologie.csv")]
    assert any("264 requêtes" in event for event in events)
    workflow = (ROOT / ".github" / "workflows" / "build-publication.yml").read_text(encoding="utf-8")
    assert "cases/case-05-netsupport/report.pdf" in workflow.split("- name: Commit publication package", 1)[1]


def test_empty_case_and_required_pieces_are_reported(tmp_path):
    assert any("aucun document" in p for p in check_case.check_case(tmp_path))
    (tmp_path / "README.md").write_text("# Présentation\n", encoding="utf-8")
    assert check_case.check_case(tmp_path) == []
    problems = check_case.check_case(tmp_path, required_files=("report.md",))
    assert any("report.md" in p and "manquant" in p for p in problems)


def test_invalid_ledger_and_register_give_diagnostics(tmp_path):
    ledger = tmp_path / "citations-ledger.json"
    ledger.write_text("[]", encoding="utf-8")
    assert any("objet JSON" in p for p in check_case.check_case(tmp_path))

    ledger.write_text(
        '{"sources":[false,{"id":1,"url":"https://example.org","title":"Exemple",'
        '"accessed":"2026-12-01","quotes":[false,{"text":"  "}]}]}',
        encoding="utf-8",
    )
    extracts = tmp_path / "source-extracts.md"
    extracts.write_text("Un extrait vérifiable.\n", encoding="utf-8")
    report = tmp_path / "report.md"
    report.write_text("Source [1].\n", encoding="utf-8")
    register = tmp_path / "evidence_register.csv"
    register.write_text(",".join(check_case.REGISTER_COLUMNS) + "\nE-001,log\n", encoding="utf-8")

    problems = check_case.check_case(tmp_path)
    assert any("source 1" in p and "objet" in p for p in problems)
    assert sum("texte de citation non vide" in p for p in problems) == 2
    assert any("evidence_register.csv" in p and "colonnes" in p for p in problems)


def test_quote_must_be_in_its_own_numbered_source_sections(tmp_path):
    (tmp_path / "report.md").write_text("Source [1].\n", encoding="utf-8")
    (tmp_path / "citations-ledger.json").write_text(
        '{"sources":[{"id":1,"url":"https://example.org","title":"Exemple",'
        '"accessed":"2026-12-01","quotes":[{"text":"Citation de contrôle."}]}]}',
        encoding="utf-8",
    )
    extracts = tmp_path / "source-extracts.md"
    extracts.write_text(
        "# Extraits\n\n## S-001 / Source attendue\n\nAutre passage.\n\n"
        "## S-002 / Autre source\n\nCitation de contrôle.\n",
        encoding="utf-8",
    )
    assert any("citation absente" in p and "S-001" in p for p in check_case.check_case(tmp_path))

    with extracts.open("a", encoding="utf-8") as handle:
        handle.write("\n## S-001 / Ajout vérifié\n\nCitation de contrôle.\n")
    assert check_case.check_case(tmp_path) == []

    extracts.write_text("# Extraits\n\nCitation de contrôle.\n", encoding="utf-8")
    assert check_case.check_case(tmp_path) == []
