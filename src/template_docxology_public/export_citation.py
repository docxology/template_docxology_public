"""Check release evidence for an unreleased Template export.

The two local publication manifests pin the bytes of the last release's citation
and Zenodo metadata. These records establish internal consistency. They do not
verify a remote release, a signature or the identity of a publisher.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path

import yaml


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if not isinstance(key, str) or key in result:
            raise ValueError("metadata keys must be unique strings")
        result[key] = value
    return result


class _MetadataLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        return _unique(self.construct_pairs(node, deep=deep))


def _mapping(value, field: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"expected an object for {field}")
    return value


def _read(root: Path, name: str) -> bytes:
    path = root / name
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError(f"missing or indirect {name}")
    return path.read_bytes()


def _yaml(raw: bytes, name: str) -> dict:
    return _mapping(yaml.load(raw, Loader=_MetadataLoader), name)


def _json(raw: bytes, name: str) -> dict:
    return _mapping(json.loads(raw, object_pairs_hook=_unique), name)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _pinned_release(root: Path, repository: str) -> tuple[dict, dict]:
    export_name = ".template-export.json"
    tree_name = ".template-publication-tree.json"
    raw_export = _read(root, export_name)
    export = _json(raw_export, export_name)
    tree = _json(_read(root, tree_name), tree_name)
    _require(export.get("schema_version") == 2, "unsupported Template export schema")
    _require(tree.get("schema_version") == "template-publication-tree/1", "unsupported publication tree schema")
    slug = repository.rsplit("/", 1)[-1]
    project = _EXPORT_NAMES.get(slug, slug)
    _require(
        export.get("exported_project") == project and export.get("source_project") == f"templates/{project}",
        "export project does not match publisher",
    )
    commit = export.get("source_commit")
    _require(isinstance(commit, str) and bool(re.fullmatch("[a-f0-9]{40}", commit)), "invalid export source commit")
    destination = _mapping(tree.get("destination"), "publication destination")
    _require(destination.get("repository") == repository, "publication destination differs from publisher")
    export_files = _mapping(export.get("files"), "export files")
    published = _mapping(tree.get("files"), "publication tree files")

    def verify(name: str, data: bytes) -> None:
        digest = hashlib.sha256(data).hexdigest()
        entry = _mapping(published.get(name), f"publication tree entry for {name}")
        _require(entry.get("sha256") == digest, f"{name} differs from the publication tree SHA-256")
        if name != export_name:
            _require(export_files.get(name) == digest, f"{name} differs from the Template export SHA-256")

    verify(export_name, raw_export)
    cff = _read(root, "CITATION.cff")
    zenodo = _read(root, ".zenodo.json")
    verify("CITATION.cff", cff)
    verify(".zenodo.json", zenodo)
    return _yaml(cff, "CITATION.cff"), _json(zenodo, ".zenodo.json")


def _release_date(value: object) -> date:
    if type(value) is date:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return date.fromisoformat(value)
    raise ValueError("expected a valid date-released in YYYY-MM-DD format")


_MANIFESTS = (".template-export.json", ".template-publication-tree.json")
# The pitch deck uses different names for its repository and source directory.
_EXPORT_NAMES = {"template-pitch-deck": "template_pitch_deck"}
_TEMPLATE_REPOSITORY = re.compile(r"docxology/(?:template_[A-Za-z0-9_.-]+|template-pitch-deck)")


def _recognizable_record(root: Path) -> bool:
    """Recognize the record format independently of its filename."""
    for name in _MANIFESTS:
        if (root / name).is_file():
            try:
                record = _json(_read(root, name), name)
            except (OSError, ValueError, RecursionError):
                # A damaged marker alone cannot identify an unrelated publisher.
                # Explicit Template metadata still takes the strict validation path.
                continue
            if name == ".template-export.json":
                if record.get("schema_version") == 2 and str(record.get("source_project")).startswith(
                    "templates/template_"
                ):
                    return True
            elif record.get("schema_version") == "template-publication-tree/1":
                return True
    return False


def _template_publisher(publication: dict) -> bool:
    slug = publication.get("github_repository")
    url = publication.get("repository_url")
    return bool(
        isinstance(slug, str)
        and _TEMPLATE_REPOSITORY.fullmatch(slug)
        or isinstance(url, str)
        and _TEMPLATE_REPOSITORY.fullmatch(url.removeprefix("https://github.com/"))
    )


def check_export_citation(
    root: Path, development: str | None, cited: str | None, version_pattern: re.Pattern[str]
) -> tuple[bool, str] | None:
    """Validate a historical release citation, or return None for the ordinary version rule."""
    config = "docs/manuscript/config.yaml"
    try:
        if not (root / config).is_file():
            _require(not _recognizable_record(root), f"Template export is missing {config}")
            return None
        manuscript = _yaml(_read(root, config), config)
        publication = _mapping(manuscript.get("publication", {}), "publication")
    except (OSError, ValueError, yaml.YAMLError, RecursionError) as error:
        # Unrelated repositories have their own manuscript validation rules.
        return (False, f"Invalid Template publication metadata: {error}") if _recognizable_record(root) else None

    if not _template_publisher(publication) and not _recognizable_record(root):
        return None
    try:
        # A first release has no earlier citation to preserve. A recorded release
        # must pass the evidence checks even when someone rewrites the CFF to
        # match development, leaving the previous release date in place.
        if publication.get("release_status") != "unreleased":
            return None
        if "last_published_version" not in publication:
            cff = _yaml(_read(root, "CITATION.cff"), "CITATION.cff")
            _require("date-released" not in cff, "unreleased Template citation has a date but no last_published_version")
            return None
        previous = publication["last_published_version"]
        _require(
            isinstance(previous, str) and bool(version_pattern.fullmatch(previous)) and previous != development,
            "expected a distinct last_published_version",
        )
        paper = _mapping(manuscript.get("paper"), "paper")
        _require(
            bool(development) and publication.get("intended_version") == paper.get("version") == development,
            "intended_version and paper.version must match the package",
        )
        repo = publication.get("github_repository")
        _require(
            isinstance(repo, str) and bool(_TEMPLATE_REPOSITORY.fullmatch(repo)),
            "invalid Template publisher repository",
        )
        repository = f"https://github.com/{repo}"
        _require(publication.get("repository_url") == repository, "repository_url differs from github_repository")
        cff, zenodo = _pinned_release(root, repository)
        _require(cff.get("repository-code") == repository, "citation repository differs from publisher")
        _require(
            previous == cited == cff.get("version") == zenodo.get("version"),
            "CITATION.cff and .zenodo.json must cite last_published_version",
        )
        released = _release_date(cff.get("date-released"))
        _require(released <= date.today(), "citation date-released is in the future")
        doi = publication.get("doi")
        _require(
            isinstance(doi, str) and bool(re.fullmatch(r"10\.5281/zenodo\.[1-9][0-9]*", doi)) and cff.get("doi") == doi,
            "missing or conflicting concept DOI",
        )
        relations = zenodo.get("related_identifiers")
        _require(
            isinstance(relations, list) and all(isinstance(item, dict) for item in relations),
            "invalid Zenodo related_identifiers",
        )
        concepts = [item for item in relations if item.get("relation") == "isVersionOf"]
        _require(
            len(concepts) == 1 and concepts[0].get("scheme") == "doi" and concepts[0].get("identifier") == doi,
            "Zenodo isVersionOf must identify the concept DOI",
        )
    except (OSError, ValueError, yaml.YAMLError, RecursionError) as error:
        return False, f"Invalid historical citation evidence: {error}"
    return (
        True,
        f"Pinned citation {previous} ({released.isoformat()}), intended version {development}. Verify the release date against the tag and deposit.",
    )
