"""One-shot, read-only examination of four historically created synthetic backup destinations.

Never operates on production HF datasets. Deliberately suppresses all private
file/path information, token values, repository URLs and exceptions in logs.
"""
from __future__ import annotations

from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
from io import StringIO
import json
import os
import re
import sys

OWNER = "AdityaSreevatsaK"
RUNS = (
    ("45124863333", "2", "2026-11-23"),
    ("45240902309", "1", "2026-11-23"),
    ("45435388468", "1", "2026-11-24"),
    ("45436984800", "1", "2026-11-24"),
)
BASELINE = {".gitattributes", "README.md"}
HEX40 = re.compile(r"[0-9a-f]{40}")
PRODUCTION = {
    OWNER + "/Taiyous-Novels",
    OWNER + "/Taiyous-Novels-Backup",
    OWNER + "/Taiyous-Manga",
}


def _date_ok(info, date):
    dt = getattr(info, "created_at", None)
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return False
    if not isinstance(dt, datetime):
        return False
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    day = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    return -86400 <= (dt - day).total_seconds() <= 172800


def _shape(names):
    """Numeric-only path classes, no file names in return values or logs."""
    metrics = dict(baseline=0, snapshots=0, files=0, fixture=0,
                   gitattrs=0, manifest=0, verification=0,
                   non_snapshot=0, invalid_sha=0, unexpected=0,
                   distinct_revisions=0)
    sha_set = set()
    for item in names:
        if item in BASELINE:
            metrics["baseline"] += 1
            continue
        if not item.startswith("snapshots/"):
            metrics["non_snapshot"] += 1
            continue
        metrics["snapshots"] += 1
        pieces = item.split("/")
        if len(pieces) < 3 or HEX40.fullmatch(pieces[1]) is None:
            metrics["invalid_sha"] += 1
            continue
        sha_set.add(pieces[1])
        tail = "/".join(pieces[2:])
        if tail == "manifest.json":
            metrics["manifest"] += 1
        elif tail == "verification.json":
            metrics["verification"] += 1
        elif tail.startswith("files/"):
            metrics["files"] += 1
            relative = tail[6:]
            if relative == ".gitattributes":
                metrics["gitattrs"] += 1
            elif relative in {
                "data/library.json", "data/acceptance-marker.json",
                "data/novels/" + "b" * 24 + " - Acceptance Fixture/source.epub",
                "data/novels/" + "b" * 24 + " - Acceptance Fixture/original.zip",
                "data/novels/" + "b" * 24 + " - Acceptance Fixture/cover.png",
            }:
                metrics["fixture"] += 1
            else:
                metrics["unexpected"] += 1
        else:
            metrics["unexpected"] += 1
    metrics["distinct_revisions"] = len(sha_set)
    return metrics


def probe(api, tokens):
    if not tokens:
        raise ValueError("No credential available")
    for token in tokens:
        if api.whoami(token=token).get("name") != OWNER:
            raise ValueError("Unexpected HF token owner")
    reports = []
    for run, attempt, date in RUNS:
        repo = f"{OWNER}/Taiyou-Backup-Acceptance-Destination-{run}-A{attempt}"
        if repo in PRODUCTION or not re.fullmatch(
                r"AdityaSreevatsaK/Taiyou-Backup-Acceptance-Destination-[1-9][0-9]{8,17}-A[1-9][0-9]*",
                repo):
            raise ValueError("Unsafe repository target")
        metrics = {"accessible": 0, "identity_ok": 0, "private": 0,
                   "created_on_run": 0, "revision_ok": 0, "items": 0,
                   "error": 0}
        for token in tokens:
            try:
                info = api.dataset_info(repo_id=repo, token=token)
                metrics["accessible"] = 1
                metrics["identity_ok"] = int(getattr(info, "id", None) == repo)
                metrics["private"] = int(info.private is True)
                metrics["created_on_run"] = int(_date_ok(info, date))
                sha = getattr(info, "sha", None)
                metrics["revision_ok"] = int(isinstance(sha, str) and bool(HEX40.fullmatch(sha)))
                if not (metrics["identity_ok"] and metrics["private"] and metrics["revision_ok"]):
                    break
                paths = api.list_repo_files(repo_id=repo, repo_type="dataset",
                                            revision=sha, token=token)
                metrics["items"] = len(paths)
                metrics["duplicate"] = len(paths) - len(set(paths))
                metrics.update(_shape(paths))
                break
            except Exception:
                metrics["error"] = 1
                continue
        reports.append(metrics)
    return reports


def main():
    if (os.getenv("GITHUB_REPOSITORY") !=
            "AdityaSreevatsaK/Taiyou-Novels-Storage-Controller"
            or os.getenv("GITHUB_REF") != "refs/heads/master"):
        return 2
    tokens = list(dict.fromkeys(t for t in (
        os.getenv("HF_DISPOSABLE_TEST_TOKEN", ""),
        os.getenv("HF_STORAGE_CONTROLLER_TOKEN", "")) if t))
    try:
        from huggingface_hub import HfApi
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = probe(HfApi(), tokens)
        for i, values in enumerate(result, 1):
            print(f"Destination probe {i}: " + " ".join(
                f"{key}={value}" for key, value in sorted(values.items())))
        print("Probe completed: " + str(len(result)))
        return 0
    except Exception:
        print("ERROR: Private destination inspection failed, no writes attempted.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
