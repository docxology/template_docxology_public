"""Exercise the two citation identities with synthetic, byte-pinned on-disk exports."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
import yaml

from template_docxology_public.compliance import audit_repo
from template_docxology_public.versioning import check_versioning

CONFIG = "docs/manuscript/config.yaml"
EXPORT = ".template-export.json"
TREE = ".template-publication-tree.json"
CFF = "CITATION.cff"
ZENODO = ".zenodo.json"
PUBLISHED = "1.2.3"
REPO = "docxology/template_example"
URL = f"https://github.com/{REPO}"
DOI = "10.5281/zenodo.123456789"


def write(path: Path, data: dict) -> None:
    text = json.dumps(data) if path.suffix == ".json" else yaml.safe_dump(data)
    path.write_text(text, encoding="utf-8")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pin(root: Path) -> None:
    export = {
        "schema_version": 2,
        "exported_project": "template_example",
        "source_project": "templates/template_example",
        "source_commit": "a" * 40,
        "files": {name: digest(root / name) for name in (CFF, ZENODO)},
    }
    write(root / EXPORT, export)
    write(
        root / TREE,
        {
            "schema_version": "template-publication-tree/1",
            "destination": {"branch": "main", "repository": URL},
            "files": {name: {"mode": 420, "sha256": digest(root / name)} for name in (CFF, ZENODO, EXPORT)},
        },
    )


@pytest.fixture
def release(repo_copy: Path) -> Path:
    config = yaml.safe_load((repo_copy / CONFIG).read_bytes())
    config["publication"].update(
        release_status="unreleased",
        intended_version=config["paper"]["version"],
        last_published_version=PUBLISHED,
        doi=DOI,
        repository_url=URL,
        github_repository=REPO,
    )
    write(repo_copy / CONFIG, config)
    cff = yaml.safe_load((repo_copy / CFF).read_bytes())
    cff.update({"repository-code": URL, "version": PUBLISHED, "date-released": "2025-03-14", "doi": DOI})
    write(repo_copy / CFF, cff)
    write(
        repo_copy / ZENODO,
        {
            "version": PUBLISHED,
            "related_identifiers": [{"scheme": "doi", "relation": "isVersionOf", "identifier": DOI}],
        },
    )
    pin(repo_copy)
    return repo_copy


def citation(root: Path) -> dict:
    return next(item for item in check_versioning(root)["checks"] if item["check"] == "versioning.citation")


def test_pinned_release_with_separate_intended_version_passes(release: Path) -> None:
    assert check_versioning(release)["ok"]
    assert audit_repo(release)["ok"]
    assert PUBLISHED in citation(release)["detail"]


def test_development_version_cannot_inherit_a_published_date(release: Path) -> None:
    cff = yaml.safe_load((release / CFF).read_bytes())
    cff["version"] = check_versioning(release)["version"]
    write(release / CFF, cff)
    assert citation(release)["status"] == "fail"
    assert not audit_repo(release)["ok"]
    pin(release)
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize("name", [CFF, ZENODO, EXPORT, TREE, CONFIG])
def test_missing_or_malformed_evidence_does_not_allow_a_mismatch(release: Path, name: str) -> None:
    path = release / name
    original = path.read_bytes()
    path.unlink()
    assert citation(release)["status"] == "fail"
    path.write_bytes(b"[]")
    assert citation(release)["status"] == "fail"
    path.write_bytes(original + b"\n" + original)
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize("name", [CFF, ZENODO, EXPORT])
def test_published_bytes_are_exact(release: Path, name: str) -> None:
    path = release / name
    path.write_bytes(path.read_bytes() + b"\n")
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize("name", [CFF, ZENODO])
@pytest.mark.parametrize("record", [EXPORT, TREE])
def test_each_pin_is_independently_required(release: Path, record: str, name: str) -> None:
    data = json.loads((release / record).read_bytes())
    del data["files"][name]
    write(release / record, data)
    if record == EXPORT:
        tree = json.loads((release / TREE).read_bytes())
        tree["files"][EXPORT]["sha256"] = digest(release / EXPORT)
        write(release / TREE, tree)
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize(
    ("file", "field", "invalid"),
    [
        (CFF, "date-released", "2025-02-29"),
        (CFF, "date-released", "20250314"),
        (CFF, "date-released", None),
        (CFF, "date-released", "9999-12-30"),
        (CFF, "repository-code", URL + "_other"),
        (CFF, "doi", DOI + "0"),
        (ZENODO, "version", "1.2.4"),
        (ZENODO, "related_identifiers", []),
        (ZENODO, "related_identifiers", [{"scheme": "doi", "relation": "isVersionOf", "identifier": DOI + "0"}]),
        (ZENODO, "related_identifiers", [{"scheme": "doi", "relation": "isPartOf", "identifier": DOI}]),
        (CONFIG, "publication.release_status", "published"),
        (CONFIG, "publication.release_status", True),
        (CONFIG, "publication.last_published_version", "1.2.4"),
        (CONFIG, "publication.intended_version", None),
        (CONFIG, "publication.intended_version", "1.3.0"),
        (CONFIG, "publication.github_repository", REPO + "_other"),
        (CONFIG, "publication.repository_url", URL + "_other"),
        (CONFIG, "publication.doi", DOI + "0"),
        (CONFIG, "paper.version", "1.3.0"),
        (TREE, "destination.repository", URL + "_other"),
        (TREE, "schema_version", 1),
        (EXPORT, "source_project", "templates/template_other"),
        (EXPORT, "source_commit", "HEAD"),
        (EXPORT, "exported_project", "template_other"),
        (EXPORT, "schema_version", 1),
    ],
)
def test_semantic_checks_survive_repinned_bytes(release: Path, file: str, field: str, invalid: object) -> None:
    record = yaml.safe_load((release / file).read_bytes())
    section, _, key = field.rpartition(".")
    target = record[section] if section else record
    if invalid is None:
        del target[key]
    else:
        target[key] = invalid
    write(release / file, record)
    if file in (CFF, ZENODO):
        pin(release)
    elif file == EXPORT:
        tree = json.loads((release / TREE).read_bytes())
        tree["files"][EXPORT]["sha256"] = digest(release / EXPORT)
        write(release / TREE, tree)
    assert citation(release)["status"] == "fail"


def test_first_release_and_ordinary_repositories_keep_strict_matching(release: Path) -> None:
    config = yaml.safe_load((release / CONFIG).read_bytes())
    del config["publication"]["last_published_version"]
    write(release / CONFIG, config)
    assert citation(release)["status"] == "fail"
    cff = yaml.safe_load((release / CFF).read_bytes())
    cff["version"] = config["paper"]["version"]
    del cff["date-released"]
    write(release / CFF, cff)
    assert citation(release)["status"] == "pass"
    (release / EXPORT).unlink()
    (release / TREE).unlink()
    assert citation(release)["status"] == "pass"
    cff["version"] = PUBLISHED
    write(release / CFF, cff)
    assert citation(release)["status"] == "fail"


def test_duplicate_version_is_rejected_even_when_file_hashes_match(release: Path) -> None:
    with (release / CFF).open("a", encoding="utf-8") as stream:
        stream.write(f"version: {PUBLISHED}\n")
    pin(release)
    assert citation(release)["status"] == "fail"


def test_conflicting_hash_keys_are_rejected(release: Path) -> None:
    path = release / TREE
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('"sha256":', '"sha256": "conflict", "sha256":'), encoding="utf-8")
    assert citation(release)["status"] == "fail"


def test_export_history_without_manifest_files_is_insufficient(release: Path) -> None:
    (release / TREE).unlink()
    (release / EXPORT).unlink()
    assert citation(release)["status"] == "fail"


def test_unrelated_marker_does_not_relax_ordinary_matching(repo_copy: Path) -> None:
    write(repo_copy / EXPORT, {"unrelated": True})
    assert citation(repo_copy)["status"] == "pass"
    cff = yaml.safe_load((repo_copy / CFF).read_bytes())
    cff["version"] = PUBLISHED
    write(repo_copy / CFF, cff)
    assert citation(repo_copy)["status"] == "fail"


@pytest.mark.parametrize("removed", [(EXPORT, TREE), (CONFIG,), (CONFIG, EXPORT), (CONFIG, TREE)])
def test_missing_release_records_cannot_restore_development_equality(release: Path, removed: tuple[str, ...]) -> None:
    cff = yaml.safe_load((release / CFF).read_bytes())
    cff["version"] = check_versioning(release)["version"]
    assert cff["date-released"] == "2025-03-14"
    write(release / CFF, cff)
    for path in removed:
        (release / path).unlink()
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize("marker", [None, '{"unrelated": true}', "{"])
def test_non_template_publisher_with_release_history_keeps_ordinary_rule(repo_copy: Path, marker: str | None) -> None:
    if marker is not None:
        (repo_copy / EXPORT).write_text(marker, encoding="utf-8")
    config = yaml.safe_load((repo_copy / CONFIG).read_bytes())
    config["publication"].update(
        release_status="unreleased",
        last_published_version=PUBLISHED,
        github_repository="docxology/library",
        repository_url="https://github.com/docxology/library",
    )
    write(repo_copy / CONFIG, config)
    cff = yaml.safe_load((repo_copy / CFF).read_bytes())
    cff["repository-code"] = config["publication"]["repository_url"]
    write(repo_copy / CFF, cff)
    assert citation(repo_copy)["status"] == "pass"
    cff["version"] = PUBLISHED
    write(repo_copy / CFF, cff)
    assert citation(repo_copy)["status"] == "fail"


def test_unrelated_metadata_without_manuscript_keeps_ordinary_rule(repo_copy: Path) -> None:
    write(repo_copy / EXPORT, {"unrelated": True})
    (repo_copy / CONFIG).unlink()
    assert citation(repo_copy)["status"] == "pass"


def test_dated_citation_requires_a_previous_release(release: Path) -> None:
    config = yaml.safe_load((release / CONFIG).read_bytes())
    del config["publication"]["last_published_version"]
    write(release / CONFIG, config)
    cff = yaml.safe_load((release / CFF).read_bytes())
    cff["version"] = config["paper"]["version"]
    write(release / CFF, cff)
    assert citation(release)["status"] == "fail"


@pytest.mark.parametrize(
    ("slug", "project", "result"),
    [
        ("template-pitch-deck", "template_pitch_deck", "pass"),
        ("template-pitch-deck", "template_example", "fail"),
        ("template-other-deck", "template_other_deck", "fail"),
    ],
)
def test_only_documented_export_alias_matches(release: Path, slug: str, project: str, result: str) -> None:
    repo = f"docxology/{slug}"
    url = f"https://github.com/{repo}"
    config = yaml.safe_load((release / CONFIG).read_bytes())
    config["publication"].update(repository_url=url, github_repository=repo)
    write(release / CONFIG, config)
    cff = yaml.safe_load((release / CFF).read_bytes())
    cff["repository-code"] = url
    write(release / CFF, cff)
    pin(release)
    export = json.loads((release / EXPORT).read_bytes())
    export.update(exported_project=project, source_project=f"templates/{project}")
    write(release / EXPORT, export)
    tree = json.loads((release / TREE).read_bytes())
    tree["destination"]["repository"] = url
    tree["files"][EXPORT]["sha256"] = digest(release / EXPORT)
    write(release / TREE, tree)
    assert citation(release)["status"] == result
