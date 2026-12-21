# Changelog

The Storage Controller uses semantic-style tags beginning with **v0.1.0**. This
is the first formal tag; previous development was merged to `master` without
versioned releases.

## Unreleased

- Actions housekeeping: PR-only supersession, shallow exact-SHA release checkout, no-upload/no-cache regression guards and standing zero-cost/retention policy; ten workflows retained, no HF changes.

- 21 December documentation refresh: record verified production title repairs, Reader repository rename, retained workflow boundaries and standing coordination responsibility; no runtime or release version changes.

### December 2026 documentation and workflow verification

- Reconcile README, contributor/AI-agent instructions, architecture, roadmap, user and operator guides, historical state and navigation with actual `master` code, closed issues and active Actions.
- Publish `CONTRIBUTING.md` and automate detection of obsolete "open issue #54/#46" and retired-workflow claims in current documentation.
- [PR #74](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/74): manual GitHub FreeWebNovel title-suffix audit and optional private-backed repair; chapter manifest, TXT title line, EPUB TOC and XHTML headings, preserving chapter prose and personal fields. Production repair and read-only follow-up screening succeeded on 20 December 2026; see [the verified operation record](docs/FREEWEBNOVEL_CHAPTER_TITLES.md#production-evidence-20-december-2026).
- Patch pinned `filelock` after the dependency-audit advisory; do not suppress vulnerability checks.
- [Cleanup PRs #76–#84](docs/HF_DISPOSABLE_DATASET_RETIREMENT_2026-12-06.md): identify, independently verify and delete **nine private synthetic acceptance datasets** (four backup sources, four backup destinations, one import). Retire all destructive one-shot test Actions and helper scripts. Production novels, manga and private backups were not removed. Older readable-folder test remains inaccessible/absent.

### Late November 2026 completed engineering work

- [PR #70](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/70): canonical `Hiatus` and `Dropped` source publication status handling with verified aliases; [issue #46](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46) closed.
- [PR #71](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/71): validate and include real embedded EPUB/ZIP covers in the novel's guarded bulk-import commit; preserve existing links; [issue #54](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54) closed.
- [PR #72](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/72): Retriever-shaped export contract, safe cloud-import cover tree, simulated partial/resume regression and synthetic live HF import ([run #45836547414](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547414)).
- Synthetic full-verified private backup and independent read-back passed ([run #45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800)). The unsupported remote-first Xet-less LFS case remains fail-closed; no production backup or restore is claimed.
- [PR #73](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/73): retire completed disposable acceptance Actions, retain production Actions and historical evidence.


- Consolidate project vision, original design decisions, current architecture and
  module ownership, incidents/lessons, operational deployment and realistic roadmap.
- Add a current zero-context AI agent playbook and short root AGENTS.md; archive the
  old comprehensive handbook for historical provenance instead of losing details.
- Add a dated project-state ledger and mandatory live Git/source/PR/issue inspection instructions for future agents; classify implemented, partial, planned, deprecated and historical capabilities.
- Align architecture and initial roadmap with the November batch uploader, local cover matching, remote-first backup and cloud import baseline; the later completed embedded-cover and four-state publication fixes are recorded above.
- Mark old migration acceptance instructions as historical, clarify that repository deletion is forbidden while the local `data/` content reset remains guarded, and enforce `master`/repository/concurrency guards on all private HF workflows.

- Add private, revision-pinned, read-only inventory, cover audit, Retriever comparison, integrity verification and HTML health report.
- Add offline regression tests, bounded concurrent deep scanning and revision-keyed local cache; no HF write operations.

### Post-v0.1.0 engineering additions (November 2026)

- Add revision-guarded multi-novel upload batches, local duplicate/edition detection and optional matching of separately supplied local `covers/` images.
- Add manifest-validated standalone cover artifact imports with unique source/book identity matching, bounded commits and safe resume after partial success.
- Complete and verify the one-time 104-cover recovery; retire its temporary workflow after completion.
- Recognise rigorously verified EPUB-only chapter layouts in read-only inspection; distinguish optional source URLs from missing required title/author data.
- Add additive source-metadata discovery, researched JSON import, review-bound batch approvals and catalogue-only repairs with private pre-change backup.
- Add cloud-only import of completed Novel-Retriever export bundles after manifest and per-ZIP SHA-256 verification.
- Add remote-first private HF snapshots using remote cryptographic object identities, plus an explicit full-verified runner fallback and a read-only readiness check.
- Standardise concise Windows START / summary / END output and allowlisted count-only GitHub Actions summaries.
- Complete the protected readable-folder production migration (89/89) and retire its one-shot workflows; retain dual-format path compatibility.

**Formerly incomplete, now delivered:** embedded cover extraction ([#54](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54)) and canonical `Hiatus`/`Dropped` source statuses ([#46](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46)). Both issues were closed 26 November 2026; remaining production acceptance limitations are documented in [the roadmap](docs/ROADMAP.md).

## [v0.1.0] — 2026-11-11

**First verified Storage Controller milestone.**

### Included
- Incremental import of novel ZIPs into a **private** Hugging Face dataset.
- Safe EPUB, ZIP and catalogue equality checks; selective repairs and stable
  book IDs with personal metadata and restored source genres preserved.
- Resumable, rate-limit-aware cover batches and cover-path catalogue updates.
- Local read-only catalogue utilities, backup-first reset, and manual private
  GitHub Actions for inspection, backups, reports and optional cover import.
- Validation for archive entry counts, expanded sizes, compression ratios,
  conflicting uploads, changed previews and concurrent remote revisions.
- Locked/tested dependencies and pinned GitHub Actions revisions.
- **87 offline tests** green on Windows and Linux with Python 3.11/3.12,
  including simulated end-to-end novel imports, EPUB repair, cover resume
  and read-only reset previews.

### Safety changes
- Removed the unsafe, backup-free dataset-clear GitHub Action and command.
- Full dataset reset remains local-only, interactive and verified-backup-first.
- Existing production Hugging Face data was **not modified during testing**.

### Known limitations
- Live Hugging Face API write integration was not part of the automated tests.
- Single-novel deletion, single-novel restore and full integrity verification
  remain future functionality.
- Historical genre restoration is an independent workflow and its missing
  external token configuration is **not** addressed in this release.
- Browser uploader limits and reader display of `coverPath` are governed by
  the separate Personal Library project.

Detailed [release notes](docs/releases/v0.1.0.md).
