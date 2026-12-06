"""Offline safety tests for private, non-mutating destination-shape probe."""
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.temporary_hf_destinations_probe import RUNS, PRODUCTION, _shape, probe


class FakeHub:
    def __init__(self, inventories):
        self.inventories = inventories

    def whoami(self, token=None):
        return {"name": "AdityaSreevatsaK"}

    def dataset_info(self, repo_id, token=None):
        if repo_id not in self.inventories:
            raise KeyError("missing")
        run = repo_id.rsplit("-", 2)[1]
        date = "2026-11-24" if run in ("45435388468", "45436984800") else "2026-11-23"
        return SimpleNamespace(
            id=repo_id, private=True, sha="a" * 40,
            created_at=datetime.fromisoformat(date).replace(tzinfo=timezone.utc))

    def list_repo_files(self, repo_id, repo_type, revision, token=None):
        assert repo_type == "dataset"
        assert revision == "a" * 40
        return list(self.inventories[repo_id])


class TestDestinationProbe(unittest.TestCase):
    def test_fixed_private_scope(self):
        self.assertEqual(len(RUNS), 4)
        self.assertEqual(len({(run, att) for run, att, _ in RUNS}), 4)
        self.assertNotIn("AdityaSreevatsaK/Taiyous-Novels", {
            f"AdityaSreevatsaK/Taiyou-Backup-Acceptance-Destination-{run}-A{attempt}"
            for run, attempt, _ in RUNS
        })
        self.assertEqual(len(PRODUCTION), 3)

    def test_known_good_and_unknown_file_classification(self):
        sha = "a" * 40
        files = [
            ".gitattributes", f"snapshots/{sha}/manifest.json",
            f"snapshots/{sha}/files/.gitattributes",
            f"snapshots/{sha}/files/data/library.json",
            f"snapshots/{sha}/files/data/novels/unexpected-title.epub",
            "other-folder/private-data.json",
        ]
        counts = _shape(files)
        self.assertEqual(counts["baseline"], 1)
        self.assertEqual(counts["manifest"], 1)
        self.assertEqual(counts["gitattrs"], 1)
        self.assertEqual(counts["fixture"], 1)
        self.assertEqual(counts["unexpected"], 1)
        self.assertEqual(counts["non_snapshot"], 1)

    def test_probe_no_delete_calls_and_numeric_only_reports(self):
        names = {
            f"AdityaSreevatsaK/Taiyou-Backup-Acceptance-Destination-{run}-A{att}":
            [".gitattributes", f"snapshots/{'a' * 40}/files/data/library.json"]
            for run, att, _ in RUNS
        }
        output = probe(FakeHub(names), ["dummy"])
        self.assertEqual(len(output), 4)
        self.assertEqual([r["accessible"] for r in output], [1] * 4)
        self.assertTrue(all(all(type(v) is int for v in report.values())
                            for report in output))


if __name__ == "__main__":
    unittest.main()
