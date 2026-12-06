"""No-network guards for temporary removal of known synthetic datasets."""
from datetime import datetime, timezone
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import temporary_cleanup_hf_acceptance_datasets as cleanup


def fake_info(repo, when="2026-11-24"):
    return SimpleNamespace(
        id=repo, sha="a" * 40, private=True,
        created_at=datetime.fromisoformat(when).replace(tzinfo=timezone.utc),
    )


class FakeHub:
    def __init__(self, datasets):
        self.datasets = datasets
        self.calls = []
        self.removed = []
        self.drift = set()

    def whoami(self, token=None):
        return {"name": cleanup.OWNER}

    def dataset_info(self, repo_id, token=None):
        if repo_id not in self.datasets:
            raise LookupError("not accessible")
        return self.datasets[repo_id][0]

    def list_repo_files(self, repo_id, repo_type, revision, token=None):
        assert repo_type == "dataset"
        assert revision == self.datasets[repo_id][0].sha
        return list(self.datasets[repo_id][1])

    def delete_repo(self, repo_id, repo_type, token, missing_ok=False):
        self.calls.append((repo_id, repo_type))
        if repo_id in self.drift:
            raise ValueError("simulated deletion failure")
        self.removed.append(repo_id)
        del self.datasets[repo_id]


class CleanupSafetyTests(unittest.TestCase):
    def test_exact_allowlist_no_production_or_other_projects(self):
        target = cleanup.candidate_map()
        self.assertEqual(len(target), 10)
        self.assertFalse(set(target) & cleanup.PROTECTED)
        self.assertEqual(sum(k.endswith("Source-45124863333-A2") for k in target), 1)
        self.assertEqual(sum(k.endswith("Destination-45436984800-A1") for k in target), 1)
        self.assertIn(cleanup.READABLE, target)
        self.assertNotIn(cleanup.ROOT + "AlphaAgent-Data", target)

    def test_synthetic_source_requires_original_marker_and_single_fixture(self):
        repo = cleanup.ROOT + "Taiyou-Backup-Acceptance-Source-45436984800-A1"
        source = cleanup.SOURCE_FIXTURE | {".gitattributes"}
        hub = FakeHub({repo: (fake_info(repo), source)})
        def read(_, __, name, token):
            return (b'{"synthetic_only":true}' if name.endswith("marker.json") else
                    json.dumps({"version":1, "books":[{
                        "id":cleanup.SYNTHETIC_ID,
                        "metadata":{"title":"Acceptance Fixture"}
                    }]}).encode())
        with patch.object(cleanup, "_read_small", side_effect=read):
            self.assertEqual(cleanup.validate(repo, "source", "2026-11-24", hub, "fake"), "a" * 40)
            hub.datasets[repo] = (fake_info(repo), source | {"data/personal/private-review.json"})
            self.assertIsNone(cleanup.validate(repo, "source", "2026-11-24", hub, "fake"))

    def test_destinations_allow_only_expected_snapshot_objects(self):
        repo = cleanup.ROOT + "Taiyou-Backup-Acceptance-Destination-45436984800-A1"
        good = {".gitattributes",
                "snapshots/" + "a" * 40 + "/manifest.json",
                "snapshots/" + "a" * 40 + "/files/data/library.json"}
        hub = FakeHub({repo: (fake_info(repo), good)})
        self.assertEqual(cleanup.validate(repo, "destination", "2026-11-24", hub, "fake"), "a"*40)
        hub.datasets[repo] = (fake_info(repo), good | {"data/novels/user-original.epub"})
        self.assertIsNone(cleanup.validate(repo, "destination", "2026-11-24", hub, "fake"))

    def test_readable_folder_must_have_only_baseline(self):
        repo = cleanup.READABLE
        hub = FakeHub({repo: (fake_info(repo, "2026-11-12"), {".gitattributes"})})
        self.assertEqual(cleanup.validate(repo, "readable", "2026-11-13", hub, "fake"), "a"*40)
        hub.datasets[repo] = (fake_info(repo, "2026-11-12"), {"README.md", "data/library.json"})
        self.assertIsNone(cleanup.validate(repo, "readable", "2026-11-13", hub, "fake"))

    def test_preview_has_zero_deletions_and_apply_is_fixed_scope(self):
        repo = cleanup.ROOT + "Taiyou-Backup-Acceptance-Destination-45436984800-A1"
        hub = FakeHub({repo: (fake_info(repo), {".gitattributes"})})
        result = cleanup.inventory(hub, ["fake"], apply=False)
        self.assertEqual((result["Verified"], result["Deleted"]), (1, 0))
        self.assertEqual(hub.calls, [])
        result = cleanup.inventory(hub, ["fake"], apply=True)
        self.assertEqual((result["Verified"], result["Deleted"]), (1, 1))
        self.assertEqual(hub.removed, [repo])
        self.assertEqual(result["Protected deletions"], 0)

    def test_bad_private_state_date_and_unrelated_import_never_deleted(self):
        repo = cleanup.ROOT + "Taiyou-Import-Acceptance-45836547414-A1"
        files = {"data/library.json", "data/novels/a/epub.epub", "data/novels/a/archive.zip"}
        info = fake_info(repo, "2026-11-26")
        hub = FakeHub({repo: (info, files)})
        with patch.object(cleanup, "_read_small", return_value=json.dumps({
            "version":1, "books":[{"metadata":{"title":"Real private novel"}}]
        }).encode()):
            result = cleanup.inventory(hub, ["fake"], apply=True)
        self.assertEqual(result["Blocked"], 1)
        self.assertEqual(hub.removed, [])

    def test_unexpected_auth_account_rejects_all_deletion(self):
        hub = FakeHub({})
        hub.whoami = lambda token=None: {"name":"SomeoneElse"}
        with self.assertRaises(ValueError):
            cleanup.inventory(hub, ["fake"], apply=True)

    def test_drift_after_initial_inventory_prevents_deletion(self):
        repo = cleanup.ROOT + "Taiyou-Backup-Acceptance-Destination-45436984800-A1"
        hub = FakeHub({repo: (fake_info(repo), {".gitattributes"})})
        real_validate = cleanup.validate
        observed = []
        def drift(name, *args):
            observed.append(name)
            return "a"*40 if len(observed) == 1 else "b"*40
        with patch.object(cleanup, "validate", side_effect=drift):
            result = cleanup.inventory(hub, ["fake"], apply=True)
        self.assertEqual(result["Delete errors"], 1)
        self.assertEqual(hub.removed, [])

if __name__ == "__main__":
    unittest.main()
