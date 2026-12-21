"""Guard current public operating docs against superseded feature claims.

Historical incident logs and dated baseline tables are intentionally excluded.
No network or private Hugging Face access is required.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

CURRENT_GUIDES = (
    "README.md",
    "AGENTS.md",
    "docs/ROADMAP.md",
    "docs/ARCHITECTURE.md",
    "docs/USER_GUIDE.md",
    "docs/OPERATIONS_AND_DEPLOYMENT.md",
)

OLD_CLAIMS = (
    "open issue #54",
    "open issue #46",
    "Hiatus and Dropped remain open",
    "does not yet extract authentic embedded",
    "current implementation accepts Completed and Ongoing only",
    "still incomplete: automatic extraction",
)


class CurrentDocumentationConsistencyTests(unittest.TestCase):
    def test_operational_guides_do_not_revive_closed_issues(self):
        for path in CURRENT_GUIDES:
            contents = (ROOT / path).read_text(encoding="utf8")
            for obsolete in OLD_CLAIMS:
                with self.subTest(path=path, claim=obsolete):
                    self.assertNotIn(obsolete.lower(), contents.lower())

    def test_shipped_status_and_cover_behaviour_is_visible(self):
        for path in ("README.md", "docs/ROADMAP.md", "docs/ARCHITECTURE.md",
                     "docs/USER_GUIDE.md", "docs/OPERATIONS_AND_DEPLOYMENT.md"):
            content = (ROOT / path).read_text(encoding="utf8")
            with self.subTest(path=path):
                self.assertIn("Hiatus", content)
                self.assertIn("Dropped", content)
                self.assertIn("cover", content.lower())

    def test_operator_guide_has_exact_active_workflow_inventory(self):
        actions = ROOT / ".github" / "workflows"
        files = {file.name for file in actions.glob("*.yml")}
        guide = (ROOT / "docs/OPERATIONS_AND_DEPLOYMENT.md").read_text(encoding="utf8")
        self.assertEqual(len(files), 10)
        for filename in files:
            with self.subTest(workflow=filename):
                self.assertIn(filename, guide)
        self.assertNotIn("hf-temporary-destination-probe.yml", files)

    def test_contributing_and_freewebnovel_guidance_linked(self):
        docs = (ROOT / "docs/README.md").read_text(encoding="utf8")
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        agent = (ROOT / "AGENTS.md").read_text(encoding="utf8")
        for text in (docs, readme, agent):
            with self.subTest(origin=text[:40]):
                self.assertIn("CONTRIBUTING.md", text)
        self.assertIn("FREEWEBNOVEL_CHAPTER_TITLES.md", docs)
        self.assertIn("FREEWEBNOVEL_CHAPTER_TITLES.md", readme)
        self.assertIn("FREEWEBNOVEL_CHAPTER_TITLES.md", agent)

    def test_production_title_repair_evidence_and_coordination(self):
        guide = (ROOT / "docs/FREEWEBNOVEL_CHAPTER_TITLES.md").read_text(encoding="utf8")
        state = (ROOT / "docs/PROJECT_STATE.md").read_text(encoding="utf8")
        agent = (ROOT / "AGENTS.md").read_text(encoding="utf8")
        for run in ("50591490519", "50591698286", "50593794946"):
            self.assertIn(run, guide)
            self.assertIn(run, state)
        self.assertIn("not an independent exhaustive", guide)
        self.assertIn("Standing coordination responsibility", agent)

    def test_documented_cleanup_does_not_claim_remaining_test_was_deleted(self):
        retirement = (ROOT / "docs/HF_DISPOSABLE_DATASET_RETIREMENT_2026-12-06.md"
                      ).read_text(encoding="utf8")
        state = (ROOT / "docs/PROJECT_STATE.md").read_text(encoding="utf8")
        for data in (retirement, state):
            self.assertIn("Taiyou-Readable-Folder-Test", data)
        self.assertIn("nine", state.lower())
        self.assertIn("9 synthetic datasets", retirement)


if __name__ == "__main__":
    unittest.main()
