"""Temporary, tightly scoped audit/cleanup of known Taiyou test HF datasets.

Production datasets are never candidates. This script must be removed after
cleanup; it is not a permanent repository-management interface.
Public GitHub output contains aggregate counts only, no private repo names.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import sys

OWNER = "AdityaSreevatsaK"
ROOT = OWNER + "/"
RUNS = (
    ("45124863333", 2, "2026-11-23"),
    ("45240902309", 1, "2026-11-23"),
    ("45435388468", 1, "2026-11-24"),
    ("45436984800", 1, "2026-11-24"),
)
IMPORT_RUN = ("45836547414", 1, "2026-11-26")
PROTECTED = frozenset({
    ROOT + "Taiyous-Novels",
    ROOT + "Taiyous-Novels-Backup",
    ROOT + "Taiyous-Manga",
    ROOT + "AlphaAgent-Data",
})
READABLE = ROOT + "Taiyou-Readable-Folder-Test"
SYNTHETIC_ID = "b" * 24
SYNTHETIC_FOLDER = f"data/novels/{SYNTHETIC_ID} - Acceptance Fixture"
BASELINE = frozenset({".gitattributes", "README.md"})
SOURCE_FIXTURE = frozenset({
    "data/library.json", "data/acceptance-marker.json",
    f"{SYNTHETIC_FOLDER}/source.epub",
    f"{SYNTHETIC_FOLDER}/original.zip",
    f"{SYNTHETIC_FOLDER}/cover.png",
})
ALLOW_MATCH = re.compile(
    r"^AdityaSreevatsaK/Taiyou-(?:"
    r"Backup-Acceptance-(?:Source|Destination)-[1-9][0-9]{8,17}-A[1-9][0-9]*"
    r"|Import-Acceptance-[1-9][0-9]{8,17}-A[1-9][0-9]*)$"
)


def candidate_map():
    values = {}
    for run_id, attempt, date in RUNS:
        for role in ("Source", "Destination"):
            repo = ROOT + f"Taiyou-Backup-Acceptance-{role}-{run_id}-A{attempt}"
            values[repo] = ("source" if role == "Source" else "destination", date)
    run_id, attempt, date = IMPORT_RUN
    values[ROOT + f"Taiyou-Import-Acceptance-{run_id}-A{attempt}"] = ("import", date)
    values[READABLE] = ("readable", "2026-11-13")
    if len(values) != 10 or any(name in PROTECTED for name in values):
        raise AssertionError("Unsafe fixed cleanup inventory")
    return values


def verify_created(info, date: str, kind: str) -> bool:
    if kind == "readable":
        return True  # manually pre-created; only empty/baseline verified below
    stamp = getattr(info, "created_at", None)
    if stamp is None:
        return False
    if isinstance(stamp, str):
        try:
            stamp = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            return False
    if not isinstance(stamp, datetime):
        return False
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    first = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    # The recorded run may have been restarted the following day.
    return first.timestamp() - 86400 <= stamp.timestamp() <= first.timestamp() + 172800


def _read_small(repo: str, revision: str, name: str, token: str) -> bytes:
    from huggingface_hub import hf_hub_download
    from pathlib import Path
    file = Path(hf_hub_download(repo_id=repo, repo_type="dataset",
                                filename=name, revision=revision, token=token))
    if file.stat().st_size > 128 * 1024:
        raise ValueError("Unexpectedly large test fixture metadata")
    return file.read_bytes()


def _source_verified(repo: str, sha: str, files: set[str], token: str) -> bool:
    if files != SOURCE_FIXTURE | (files & BASELINE):
        return False
    try:
        marker = json.loads(_read_small(repo, sha, "data/acceptance-marker.json", token))
        catalogue = json.loads(_read_small(repo, sha, "data/library.json", token))
        books = catalogue.get("books")
        return (marker == {"synthetic_only": True}
                and catalogue.get("version") == 1
                and isinstance(books, list) and len(books) == 1
                and books[0].get("id") == SYNTHETIC_ID
                and books[0].get("metadata", {}).get("title") == "Acceptance Fixture")
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
        return False


def _destination_verified(files: set[str]) -> bool:
    entries = files - BASELINE
    if not entries:
        return True  # a created-but-unused synthetic destination
    for name in entries:
        if not name.startswith("snapshots/"):
            return False
        parts = name.split("/")
        if (len(parts) < 3 or not re.fullmatch(r"[0-9a-f]{40}", parts[1])):
            return False
        tail = "/".join(parts[2:])
        if tail not in {"manifest.json", "verification.json"} and not (
            tail.startswith("files/") and tail[6:] in SOURCE_FIXTURE
        ):
            return False
    return True


def _import_verified(repo: str, sha: str, files: set[str], token: str) -> bool:
    if "data/library.json" not in files or any(
        name not in BASELINE and not name.startswith("data/novels/")
        and name != "data/library.json" for name in files
    ):
        return False
    try:
        catalogue = json.loads(_read_small(repo, sha, "data/library.json", token))
        books = catalogue.get("books")
        if not (catalogue.get("version") == 1 and isinstance(books, list)
                and len(books) == 3):
            return False
        titles = {b.get("metadata", {}).get("title") for b in books}
        if titles != {"Verified Synthetic Series 00", "Verified Synthetic Series 01",
                      "Synthetic Embedded Cover"}:
            return False
        for book in books:
            meta = book.get("metadata", {})
            url = meta.get("sourceUrl") or meta.get("source_url") or ""
            if not (isinstance(url, str) and
                    (url.startswith("https://example.invalid/")
                     or not url)):
                return False
            if book.get("epubPath") not in files or book.get("archivePath") not in files:
                return False
        return True
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
        return False


def validate(repo: str, kind: str, date: str, api, token: str):
    """Return pinned source SHA only when all synthetic provenance checks pass."""
    if (repo in PROTECTED or repo not in candidate_map()
            or candidate_map()[repo] != (kind, date)
            or (kind != "readable" and not ALLOW_MATCH.fullmatch(repo))):
        return None
    info = api.dataset_info(repo_id=repo, token=token)
    if (getattr(info, "id", repo) != repo or getattr(info, "private", False) is not True
            or not re.fullmatch(r"[0-9a-f]{40}", str(getattr(info, "sha", "")))
            or not verify_created(info, date, kind)):
        return None
    sha = info.sha
    names = api.list_repo_files(repo_id=repo, repo_type="dataset",
                                revision=sha, token=token)
    if len(names) != len(set(names)):
        return None
    files = set(names)
    valid = (files.issubset(BASELINE) if kind == "readable" else
             _source_verified(repo, sha, files, token) if kind == "source" else
             _destination_verified(files) if kind == "destination" else
             _import_verified(repo, sha, files, token))
    return sha if valid else None


def inventory(api, tokens: list[str], *, apply: bool):
    target = candidate_map()
    if not tokens:
        raise ValueError("No authenticated secret available")
    for token in tokens:
        user = api.whoami(token=token)
        if not isinstance(user, dict) or user.get("name") != OWNER:
            raise ValueError("Connected token is not the expected owner")
    stats = {"Candidates": len(target), "Verified": 0,
             "Inaccessible or absent": 0, "Blocked": 0,
             "Deleted": 0, "Delete errors": 0, "Protected deletions": 0}
    # Only group-level results, never private dataset names/IDs or file paths.
    for kind in ("source", "destination", "import", "readable"):
        for outcome in ("Verified", "Blocked", "Inaccessible"):
            stats[f"{outcome} {kind}"] = 0
    verified = []
    for repo, (kind, date) in target.items():
        accessible = False
        authorised = None
        sha = None
        for token in tokens:
            try:
                info = api.dataset_info(repo_id=repo, token=token)
                accessible = True
                sha = validate(repo, kind, date, api, token)
                if sha:
                    authorised = token
                    break
            except Exception:
                continue
        if authorised:
            verified.append((repo, kind, date, sha, authorised))
            stats["Verified"] += 1
            stats[f"Verified {kind}"] += 1
        elif accessible:
            stats["Blocked"] += 1
            stats[f"Blocked {kind}"] += 1
        else:
            stats["Inaccessible or absent"] += 1
            stats[f"Inaccessible {kind}"] += 1
    if apply:
        for repo, kind, date, sha, token in verified:
            try:
                if repo in PROTECTED:
                    raise AssertionError("Protected dataset can never be deleted")
                # Re-check exact metadata, contents and SHA immediately before write.
                if validate(repo, kind, date, api, token) != sha:
                    raise ValueError("Dataset changed since inventory")
                api.delete_repo(repo_id=repo, repo_type="dataset",
                                token=token, missing_ok=False)
                stats["Deleted"] += 1
            except Exception:
                stats["Delete errors"] += 1
    return stats


def main():
    if (os.environ.get("GITHUB_REPOSITORY") !=
            "AdityaSreevatsaK/Taiyou-Novels-Storage-Controller"
            or os.environ.get("GITHUB_REF") != "refs/heads/master"):
        print("ERROR: Trusted Controller master required", file=sys.stderr)
        return 2
    apply = os.environ.get("HF_TEST_DATASET_CLEANUP_MODE") == "apply"
    if os.environ.get("HF_TEST_DATASET_CLEANUP_MODE") not in ("audit", "apply"):
        print("ERROR: Invalid audit mode", file=sys.stderr)
        return 2
    if apply and os.environ.get("HF_TEST_DATASET_CLEANUP_APPROVED") != "DELETE_EXACT_SYNTHETIC_ONLY":
        print("ERROR: Cleanup guard disabled", file=sys.stderr)
        return 2
    tokens = list(dict.fromkeys(filter(None, [
        os.environ.get("HF_DISPOSABLE_TEST_TOKEN"),
        os.environ.get("HF_STORAGE_CONTROLLER_TOKEN"),
    ])))
    try:
        from huggingface_hub import HfApi
        stats = inventory(HfApi(), tokens, apply=apply)
        for key, value in stats.items():
            print(f"{key}: {value}")
        if stats["Protected deletions"]:
            raise AssertionError("Safety invariant violated")
        return 0 if not stats["Delete errors"] else 1
    except Exception:
        print("ERROR: Restricted HF dataset cleanup failed; no broad deletion attempted.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
