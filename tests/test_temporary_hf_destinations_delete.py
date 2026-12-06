"""Offline, no-network guard tests for exact four private synthetic deletions."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile, ZipInfo
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import temporary_hf_destinations_delete as cleanup
from taiyou_storage.disposable_backup_acceptance import synthetic_files

BASELINE = b"*.zip filter=lfs diff=lfs merge=lfs -text\n"
SRC = "a" * 40
DEST = "b" * 40


class FakeHF:
    def __init__(self):
        self.items = {}
        self.deleted = []
        self.reads = []

    def add(self, run, attempt, date, *, full=False):
        repo = cleanup.target(run, attempt)
        prefix = f"snapshots/{SRC}/"
        original = synthetic_files()
        subset = set(original) if full else {
            "data/library.json", "data/acceptance-marker.json"}
        data = {".gitattributes": BASELINE}
        for name in subset:
            data[prefix + "files/" + name] = original[name]
        data[prefix + "files/.gitattributes"] = BASELINE
        if full:
            files = sorted(subset | {".gitattributes"})
            data[prefix + "manifest.json"] = json.dumps({
                "source_repo": f"AdityaSreevatsaK/Taiyou-Backup-Acceptance-Source-{run}-A{attempt}",
                "source_revision": SRC,
                "files": [{
                    "path": name, "sha256": sha256(
                        BASELINE if name == ".gitattributes" else original[name]).hexdigest(),
                    "size": len(BASELINE if name == ".gitattributes" else original[name])
                } for name in files]
            }).encode()
        self.items[repo] = [SimpleNamespace(
            id=repo, private=True, sha=DEST,
            created_at=datetime.fromisoformat(date).replace(tzinfo=timezone.utc)), data]
        return repo

    def whoami(self, token=None):
        return {"name": cleanup.OWNER}

    def dataset_info(self, repo_id, token=None):
        return self.items[repo_id][0]

    def list_repo_files(self, repo_id, repo_type, revision, token=None):
        assert repo_type == "dataset"
        assert revision == self.items[repo_id][0].sha
        return list(self.items[repo_id][1])

    def delete_repo(self, repo_id, repo_type, token, missing_ok=False):
        assert repo_type == "dataset"
        self.deleted.append(repo_id)
        del self.items[repo_id]

    def repo_exists(self, repo_id, repo_type, token):
        return repo_id in self.items


def read_fixture(api):
    def read(repo, sha, token, name, cap):
        assert sha == api.items[repo][0].sha
        value = api.items[repo][1][name]
        assert len(value) <= cap
        api.reads.append((repo, name))
        return value
    return read


def retime(original: bytes, replace: dict[str, bytes] | None = None) -> bytes:
    """Repackage identical content with a different ZIP entry date."""
    replace = replace or {}
    buffer = BytesIO()
    with ZipFile(BytesIO(original)) as before, ZipFile(buffer, "w") as after:
        for entry in before.infolist():
            copied = ZipInfo(entry.filename, date_time=(2002, 1, 3, 4, 5, 6))
            copied.compress_type = entry.compress_type
            copied.external_attr = entry.external_attr
            copied.create_system = entry.create_system
            copied.extra = entry.extra
            copied.comment = entry.comment
            after.writestr(copied, replace.get(entry.filename, before.read(entry)))
    return buffer.getvalue()


class ExactDestinationCleanupTests(unittest.TestCase):
    def test_only_known_four_destination_names(self):
        values = {cleanup.target(run, att) for run, att, _ in cleanup.RUNS}
        self.assertEqual(len(values), 4)
        for protected in ("Taiyous-Novels", "Taiyous-Novels-Backup",
                          "Taiyous-Manga", "AlphaAgent-Data"):
            self.assertFalse(any(name.endswith("/" + protected) for name in values))
        for value in ("45436984800", "45124863333"):
            with self.assertRaises(ValueError):
                cleanup.target(value, "99")

    def test_partial_and_full_snapshots_pass_only_exact_byte_verification(self):
        hub = FakeHF()
        for i, (run, att, date) in enumerate(cleanup.RUNS):
            hub.add(run, att, date, full=i == 3)
        with patch.object(cleanup, "_read", side_effect=read_fixture(hub)):
            for run, att, date in cleanup.RUNS:
                self.assertEqual(cleanup.validate(hub, "token", run, att, date), DEST)
            result = cleanup.cleanup(hub, ["token"])
        self.assertEqual(result["Verified"], 4)
        self.assertEqual(result["Deleted"], 4)
        self.assertEqual(result["Gone confirmed"], 4)
        self.assertEqual(result["Protected deletions"], 0)


    def test_full_archive_timestamp_variation_is_content_equivalent(self):
        hub = FakeHF()
        run, att, date = cleanup.RUNS[3]
        repo = hub.add(run, att, date, full=True)
        source = synthetic_files()
        ep = next(name for name in source if name.endswith("/source.epub"))
        original = next(name for name in source if name.endswith("/original.zip"))
        updated_epub = retime(source[ep])
        updated_zip = retime(source[original], {"source.epub": updated_epub})
        self.assertNotEqual(updated_epub, source[ep])
        self.assertNotEqual(updated_zip, source[original])
        self.assertTrue(cleanup._archive_equivalent(updated_epub, source[ep], epub=True))
        self.assertTrue(cleanup._archive_equivalent(updated_zip, source[original]))
        prefix = f"snapshots/{SRC}/files/"
        hub.items[repo][1][prefix + ep] = updated_epub
        hub.items[repo][1][prefix + original] = updated_zip
        receipt_name = f"snapshots/{SRC}/manifest.json"
        receipt = json.loads(hub.items[repo][1][receipt_name])
        for entry in receipt["files"]:
            if entry["path"] in {ep, original}:
                payload = updated_epub if entry["path"] == ep else updated_zip
                entry["sha256"] = sha256(payload).hexdigest()
                entry["size"] = len(payload)
        hub.items[repo][1][receipt_name] = json.dumps(receipt).encode()
        with patch.object(cleanup, "_read", side_effect=read_fixture(hub)):
            self.assertEqual(cleanup.validate(hub, "token", run, att, date), DEST)

    def test_archive_payload_tampering_is_never_accepted_as_timestamp_variance(self):
        fixtures = synthetic_files()
        epub = next(name for name in fixtures if name.endswith("/source.epub"))
        stored = fixtures[epub]
        with ZipFile(BytesIO(stored)) as z:
            original = z.read("OEBPS/chapter.xhtml")
        bad = retime(stored, {"OEBPS/chapter.xhtml":
                             original.replace(b"Fictional acceptance",
                                              b"Private unpublished")})
        self.assertFalse(cleanup._archive_equivalent(bad, stored, epub=True))

    def test_synthetic_file_mutation_blocks_deletion(self):
        hub = FakeHF()
        run, att, date = cleanup.RUNS[0]
        repo = hub.add(run, att, date)
        key = f"snapshots/{SRC}/files/data/library.json"
        hub.items[repo][1][key] += b"malicious book data"
        with patch.object(cleanup, "_read", side_effect=read_fixture(hub)):
            result = cleanup.cleanup(hub, ["token"])
        self.assertEqual(result["Deleted"], 0)
        self.assertEqual(hub.deleted, [])

    def test_unexpected_path_or_manifest_blocks_deletion(self):
        hub = FakeHF()
        run, att, date = cleanup.RUNS[3]
        repo = hub.add(run, att, date, full=True)
        prefix = f"snapshots/{SRC}/"
        with patch.object(cleanup, "_read", side_effect=read_fixture(hub)):
            hub.items[repo][1][prefix + "personal-user-data.json"] = b"real"
            self.assertIsNone(cleanup.validate(hub, "token", run, att, date))
            del hub.items[repo][1][prefix + "personal-user-data.json"]
            receipt = prefix + "manifest.json"
            hub.items[repo][1][receipt] = hub.items[repo][1][receipt].replace(
                b'"size": ', b'"size": 999')
            self.assertIsNone(cleanup.validate(hub, "token", run, att, date))

    def test_different_default_gitattributes_and_public_dataset_block(self):
        hub = FakeHF()
        run, att, date = cleanup.RUNS[0]
        repo = hub.add(run, att, date)
        hub.items[repo][1][".gitattributes"] = b"different attributes"
        with patch.object(cleanup, "_read", side_effect=read_fixture(hub)):
            self.assertIsNone(cleanup.validate(hub, "token", run, att, date))
            hub.items[repo][1][".gitattributes"] = BASELINE
            hub.items[repo][0].private = False
            self.assertIsNone(cleanup.validate(hub, "token", run, att, date))

    def test_unexpected_identity_prevents_all_deletion(self):
        hub = FakeHF()
        hub.whoami = lambda token=None: {"name": "SomeoneElse"}
        with self.assertRaises(ValueError):
            cleanup.cleanup(hub, ["token"])


if __name__ == "__main__":
    unittest.main()
