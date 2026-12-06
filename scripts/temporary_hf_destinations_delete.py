"""Delete only four exactly identified HF synthetic backup destinations.

This module is temporary. It has NO generic repo-name or prefix deletion API.
Checks immutable owner, creation window, repo SHA, exact snapshot inventory,
the known synthetic fixture bytes and, if present, manifest entries/hashes.
It never prints private file paths, contents, IDs or HF exception messages.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys

from taiyou_storage.disposable_backup_acceptance import synthetic_files

OWNER = "AdityaSreevatsaK"
RUNS = (
    ("45124863333", "2", "2026-11-23"),
    ("45240902309", "1", "2026-11-23"),
    ("45435388468", "1", "2026-11-24"),
    ("45436984800", "1", "2026-11-24"),
)
HEX40 = re.compile(r"[0-9a-f]{40}")
ROOT_BASE = frozenset({".gitattributes"})
SOURCE_BASE = ".gitattributes"
PRECONDITION = "DELETE_VERIFIED_FOUR_SYNTHETIC_DESTINATIONS"


def target(run: str, attempt: str) -> str:
    if (run, attempt) not in {(r, a) for r, a, _ in RUNS}:
        raise ValueError("Unrecognised synthetic test run")
    return f"{OWNER}/Taiyou-Backup-Acceptance-Destination-{run}-A{attempt}"


def _creation_matches(value, date: str) -> bool:
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return False
    if not isinstance(value, datetime):
        return False
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    window_start = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    return -86400 <= (value - window_start).total_seconds() <= 172800


def _read(repo: str, sha: str, token: str, path: str, max_size: int) -> bytes:
    from huggingface_hub import hf_hub_download
    source = Path(hf_hub_download(repo_id=repo, repo_type="dataset",
                                  revision=sha, filename=path, token=token))
    if not (0 < source.stat().st_size <= max_size):
        raise ValueError("Synthetic file fails size guard")
    return source.read_bytes()


def validate(api, token: str, run: str, attempt: str, date: str):
    """Pinned private snapshot identity or None. Never delete here."""
    repo = target(run, attempt)
    try:
        info = api.dataset_info(repo_id=repo, token=token)
        if (getattr(info, "id", None) != repo or info.private is not True
                or not _creation_matches(getattr(info, "created_at", None), date)
                or not isinstance(info.sha, str) or HEX40.fullmatch(info.sha) is None):
            return None
        sha = info.sha
        paths = api.list_repo_files(repo_id=repo, repo_type="dataset",
                                    revision=sha, token=token)
        if not paths or len(paths) != len(set(paths)):
            return None
        files = set(paths)
        root = files & ROOT_BASE
        if root != ROOT_BASE:
            return None
        others = files - ROOT_BASE
        if not others:
            return None
        revisions = {
            item.split("/")[1] for item in others
            if item.startswith("snapshots/") and len(item.split("/")) >= 3
        }
        if len(revisions) != 1:
            return None
        src_sha = next(iter(revisions))
        if HEX40.fullmatch(src_sha) is None:
            return None
        prefix = f"snapshots/{src_sha}/"
        original = synthetic_files()
        available = set(original) | {SOURCE_BASE}
        copied = {
            item[len(prefix + "files/"):]
            for item in others if item.startswith(prefix + "files/")
        }
        # Partial tests wrote a few known fixture files before aborting.
        # Completed test contains all 5 fixtures and default .gitattributes.
        if not copied or not copied.issubset(available) or SOURCE_BASE not in copied:
            return None
        receipt = prefix + "manifest.json"
        expected_paths = {prefix + "files/" + name for name in copied}
        if receipt in others:
            if copied != available or run != "45436984800":
                return None
            expected_paths.add(receipt)
        if others != expected_paths:
            return None
        # Every copied file must be EXACTLY original synthetic fixture data.
        # In the full-verified run the source's HF-generated .gitattributes
        # must match the separately created destination's baseline file.
        baseline = _read(repo, sha, token, SOURCE_BASE, 64 * 1024)
        verified = {}
        for relative in sorted(copied):
            payload = _read(
                repo, sha, token, prefix + "files/" + relative,
                16 * 1024 * 1024)
            expected = baseline if relative == SOURCE_BASE else original[relative]
            if payload != expected:
                return None
            verified[relative] = (len(payload), sha256(payload).hexdigest())
        if receipt in others:
            manifest = json.loads(_read(repo, sha, token, receipt, 256 * 1024))
            expected_source = (
                f"{OWNER}/Taiyou-Backup-Acceptance-Source-{run}-A{attempt}")
            if (not isinstance(manifest, dict)
                    or manifest.get("source_repo") != expected_source
                    or manifest.get("source_revision") != src_sha
                    or not isinstance(manifest.get("files"), list)
                    or len(manifest["files"]) != len(copied)):
                return None
            actual = {}
            for record in manifest["files"]:
                if (not isinstance(record, dict)
                        or not isinstance(record.get("path"), str)
                        or record["path"] in actual
                        or not isinstance(record.get("sha256"), str)
                        or type(record.get("size")) is not int):
                    return None
                actual[record["path"]] = (record["size"], record["sha256"])
            if actual != verified:
                return None
        # Verify no remote updates were made during read/byte checks.
        latest = api.dataset_info(repo_id=repo, token=token)
        if latest.sha != sha or latest.private is not True:
            return None
        return sha
    except Exception:
        # Never log private APIs' error bodies, filenames or URLs.
        return None


def cleanup(api, tokens: list[str]):
    if not tokens:
        raise ValueError("Missing restricted credential")
    for token in tokens:
        identity = api.whoami(token=token)
        if not isinstance(identity, dict) or identity.get("name") != OWNER:
            raise ValueError("Unexpected account token")
    totals = {"Candidates": 4, "Verified": 0, "Blocked": 0,
              "Deleted": 0, "Delete errors": 0,
              "Protected deletions": 0, "Gone confirmed": 0}
    for run, attempt, date in RUNS:
        repo = target(run, attempt)
        good_token = None
        pinned_sha = None
        for token in tokens:
            pinned_sha = validate(api, token, run, attempt, date)
            if pinned_sha is not None:
                good_token = token
                break
        if good_token is None:
            totals["Blocked"] += 1
            continue
        totals["Verified"] += 1
        try:
            if validate(api, good_token, run, attempt, date) != pinned_sha:
                raise ValueError("Private snapshot changed")
            # Only this exact four-ID, synthetically verified repo can be
            # deleted. No production repo or source IDs are accepted by target.
            api.delete_repo(repo_id=repo, repo_type="dataset",
                            token=good_token, missing_ok=False)
            totals["Deleted"] += 1
            if not api.repo_exists(repo_id=repo, repo_type="dataset",
                                   token=good_token):
                totals["Gone confirmed"] += 1
        except Exception:
            totals["Delete errors"] += 1
    return totals


def main():
    if (os.getenv("GITHUB_REPOSITORY") !=
            "AdityaSreevatsaK/Taiyou-Novels-Storage-Controller"
            or os.getenv("GITHUB_REF") != "refs/heads/master"
            or os.getenv("HF_EXACT_DESTINATION_CLEANUP") != PRECONDITION):
        print("ERROR: Trusted explicit cleanup context required.", file=sys.stderr)
        return 2
    tokens = list(dict.fromkeys(filter(None, (
        os.getenv("HF_DISPOSABLE_TEST_TOKEN"),
        os.getenv("HF_STORAGE_CONTROLLER_TOKEN")))))
    try:
        from huggingface_hub import HfApi
        totals = cleanup(HfApi(), tokens)
        for name, value in totals.items():
            print(f"{name}: {value}")
        if totals["Delete errors"] or totals["Protected deletions"]:
            return 1
        return 0
    except Exception:
        print("ERROR: Exact synthetic cleanup refused; no broad deletion.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
