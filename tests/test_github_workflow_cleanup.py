"""Prevent retired maintenance workflows and public novel data exports from returning."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
RETAINED = {
    "ci.yml", "hf-inspect.yml", "hf-private-backup.yml",
    "hf-private-reports.yml", "hf-cloud-import.yml", "hf-live-readiness.yml", "hf-restore-genres.yml",
    "hf-upload-covers-artifact.yml", "hf-fix-freewebnovel-titles.yml", "release.yml",
}
RETIRED = {
    "hf-migrate-readable-folders.yml",
    "one-shot-one-novel-pilot-20261114.yml",
    "one-shot-verify-private-backup-20261113.yml",
    "prune-reviewed-branches.yml",
    "prune-superseded-readable-branches-once.yml",
    "readable-folder-acceptance.yml",
    "readable-folder-preflight-once.yml",
    "readable-migration-readiness.yml",
    "hf-disposable-backup-acceptance.yml",
    "hf-disposable-full-verified-acceptance.yml",
    "hf-disposable-cloud-import-acceptance.yml",
    "hf-temporary-test-dataset-cleanup.yml",
    "hf-temporary-destination-probe.yml",
}


class GitHubWorkflowCleanupTests(unittest.TestCase):
    def test_only_supported_workflows_remain(self):
        actual = {p.name for p in WORKFLOWS.glob("*.yml")}
        self.assertEqual(actual, RETAINED)
        self.assertTrue(RETIRED.isdisjoint(actual))

    def test_all_private_hf_workflows_are_repository_and_master_gated(self):
        for path in sorted(WORKFLOWS.glob("hf-*.yml")):
            yml = path.read_text(encoding="utf-8")
            with self.subTest(workflow=path.name):
                self.assertIn(
                    "github.repository == 'AdityaSreevatsaK/Taiyou-Novels-Storage-Controller'",
                    yml,
                )
                self.assertIn("github.ref == 'refs/heads/master'", yml)
                self.assertIn("group: hf-storage-controller", yml)
                self.assertEqual(sum(line == "concurrency:" for line in yml.splitlines()), 1)
                self.assertIn("cancel-in-progress: false", yml)

    def test_private_checks_are_explicit_read_only_and_do_not_upload_artifacts(self):
        yml = (WORKFLOWS / "hf-inspect.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", yml)
        self.assertIn("refs/heads/master", yml)
        self.assertIn("contents: read", yml)
        self.assertIn("HF_INSPECTION_READ_TOKEN", yml)
        self.assertIn("HF_STORAGE_CONTROLLER_TOKEN", yml)
        self.assertIn("taiyou_storage.github_checks", yml)
        self.assertIn("default: manifest", yml)
        self.assertIn("          - deep", yml)
        self.assertNotIn("actions/upload-artifact", yml)
        self.assertNotIn("--apply", yml)
        self.assertNotIn("contents: write", yml)
        self.assertNotIn("taiyou_storage.reset", yml)

    def test_cover_import_uses_current_novel_retriever(self):
        yml = (WORKFLOWS / "hf-upload-covers-artifact.yml").read_text(encoding="utf-8")
        self.assertIn("repository: RichardDaffern/Novel-Retriever", yml)
        self.assertNotIn("RichardDaffern/Novel_Library", yml)

    def test_freewebnovel_title_repair_is_manual_and_backup_guarded(self):
        yml = (WORKFLOWS / "hf-fix-freewebnovel-titles.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", yml)
        self.assertIn("default: false", yml)
        self.assertIn("HF_STORAGE_CONTROLLER_TOKEN", yml)
        self.assertIn("HF_INSPECTION_READ_TOKEN", yml)
        self.assertIn("--task freewebnovel-titles", yml)
        self.assertIn("--apply", yml)
        self.assertNotIn("actions/upload-artifact", yml)
        self.assertNotIn("contents: write", yml)
        self.assertNotIn("push:", yml)

    def test_workflows_do_not_upload_or_cache_by_default(self):
        for path in WORKFLOWS.glob("*.yml"):
            yml = path.read_text(encoding="utf-8")
            with self.subTest(workflow=path.name):
                self.assertNotIn("actions/upload-artifact", yml)
                self.assertNotIn("actions/cache", yml)
                self.assertNotRegex(yml, r"(?m)^\\s+cache\\s*:")

    def test_ci_only_supersedes_same_pull_request(self):
        yml = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("github.event.pull_request.number", yml)
        self.assertIn("format('run-{0}', github.run_id)", yml)
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", yml)
        self.assertIn("branches: [master]", yml)
        self.assertIn("workflow_dispatch:", yml)
        self.assertIn("schedule:", yml)
        self.assertIn("os: [ubuntu-latest, windows-latest]", yml)
        self.assertIn("python-version: ['3.11', '3.12']", yml)

    def test_release_keeps_exact_sha_and_remote_tag_guards(self):
        yml = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        self.assertIn("fetch-depth: 1", yml)
        self.assertIn("ref: ${{ github.event.workflow_run.head_sha }}", yml)
        self.assertIn("git ls-remote origin refs/heads/master", yml)
        self.assertIn("git ls-remote --tags origin", yml)
        self.assertIn("refusing to move it", yml)
        self.assertIn("cancel-in-progress: false", yml)

    def test_offline_ci_does_not_access_private_hf(self):
        yml = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("unittest discover", yml)
        self.assertNotIn("HF_STORAGE_CONTROLLER_TOKEN", yml)
        self.assertNotIn("HF_INSPECTION_READ_TOKEN", yml)

    def test_dependency_audit_runs_without_hugging_face_secrets(self):
        yml = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("dependency-audit:", yml)
        self.assertIn("python -m pip_audit -r requirements.txt", yml)
        self.assertIn("schedule:", yml)
        self.assertIn("contents: read", yml)
        self.assertNotIn("secrets.", yml)
        self.assertNotIn("actions/upload-artifact", yml)


if __name__ == "__main__":
    unittest.main()
