# Project state snapshot

**Purpose:** a compact evidence-backed snapshot for agents and maintainers starting without prior conversation context.

> **This is a dated snapshot, not a live status API.** Latest review baseline: remote `master` `512e95f9f36b346100aae940ee531e1070c20f59` on **21 December 2026**, with only `master` observed before this documentation branch, no open PRs/issues, ten active workflow files, [five successful master CI jobs #47761867030](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47761867030) and [successful scheduled dependency audit #50794806262](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50794806262). Latest published code release observed: `v0.1.0`; no standalone hosted Controller service. Earlier 7 December review baseline was `b365f03aa1452d7d5354d1277782067a43ce609d`. The original 21 November baseline (`a40c01173df425aa94c445e7e221fd61f8e7fb34`) and intermediate dated sections below are **historical** and may be superseded. Always refresh [AGENTS.md](../AGENTS.md) and [AI agent playbook](AI_AGENT_PLAYBOOK.md) before substantial work.


## Actions housekeeping baseline, 21 December 2026

At master `0321123673c9bc76b5932455b54cf88635fa3ddd` ([CI #50869051846](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50869051846)), ten active workflow files, 461 historical runs and zero listed Actions artefacts were observed. No configured Actions cache; live cache inventory and administrative retention settings unknown. See [housekeeping and retention](GITHUB_ACTIONS.md#actions-housekeeping-and-retention) for evidence preservation, PR-only supersession and zero-cost policy. No historical runs, private data or release assets deleted by this review.

## Current verified capabilities at 21 December 2026

- **Implemented:** EPUB/ZIP genuine embedded-cover selection and same-commit `metadata.coverPath` when no stronger local sidecar or existing link exists ([PR #71](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/71), issue #54 closed).
- **Implemented:** Canonical source publication `Completed`, `Ongoing`, `Hiatus`, `Dropped` with verified aliases, preserving existing personal reading state ([PR #70](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/70), issue #46 closed).
- **Implemented, default preview:** `hf-fix-freewebnovel-titles.yml` checks the first three chapter title representations and audits the entire book if contaminated; applying title-only repairs requires private per-book backups and source revision guards ([PR #74](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/74)). **Production-applied and follow-up screening verified on 20 December.** See the [operation record](FREEWEBNOVEL_CHAPTER_TITLES.md#production-evidence-20-december-2026).
- **Live synthetic evidence, not production acceptance:** private HF three-novel/one-cover import [#45836547414](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547414); full-verified synthetic backup [#45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800); source/destination LFS lacking Xet hash fails closed for remote-first.
- **Retired historical test infrastructure:** nine private synthetic datasets removed after provenance/content verification; temporary destructive one-shot Actions, helper scripts and tests removed. The inaccessible/absent `Taiyou-Readable-Folder-Test` was not removed.
- **Not implemented:** automatic full-library restore, single-book restore/delete launchers (`08`, `09`), cross-repository end-to-end production import/Reader acceptance. Normal private backup, cloud import and inspection Actions remain active.

## Production checkpoint, 20 December 2026

On 20 December 2026, production preview [#50591490519](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50591490519) screened all 36 eligible FreeWebNovel novels and fully audited 28,393 chapter titles, identifying 28,347 corrections and zero blocked novels. Authorised apply [#50591698286](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50591698286) completed 36 repairs with 36 independently hash-verified private per-book backups, zero blocked novels and successful CI job conclusion. The read-only post-repair preview [#50593794946](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50593794946) screened 36 novels, triggered zero and reported zero corrections/blocked novels. It audited zero full chapter sets because no opening-three-title trigger remained; this is not an independent exhaustive post-write audit or authenticated Reader acceptance. Counts are dated, not a live catalogue inventory.

The Reader repository is now `AdityaSreevatsaK/Taiyous-Novel-Library` (same GitHub repository ID observed through the former name); no Controller data path or dependency contract changed by the rename. The current review used remote source and GitHub evidence, not a local working tree or direct authenticated HF/Reader access. Historical sidebar entries and run history are not active YAML; preserve useful evidence and inspect current retention/permissions before any deletion.

## Final acceptance-dataset cleanup, 7 December 2026

The four remaining private backup destinations were inspected and independently
verified as **synthetic-only**. The previous cleanup's restrictive allowlist
missed the automatic copy of `.gitattributes` under backup snapshots;
the remaining fully verified EPUB/ZIP archive also had differing ZIP entry
timestamps despite byte-identical stored fictional chapter content.

- [Probe #47695207567](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695207567): zero unexpected snapshot file paths across four destinations.
- [Verified deletion #47695849705](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695849705): three partial backup destinations removed, 3 disappearances confirmed.
- [Verified full-backup deletion #47696569234](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47696569234): last full backup destination removed, disappearance confirmed; verified contents, embedded EPUB, metadata and private manifest independently.
- Including the earlier five source/import deletions, the Controller now has **nine confirmed synthetic dataset deletions**, zero deletion errors and no protected dataset removals.
- The one-shot inventory/deletion Action, temporary helpers and CI-only tests are retired. Production backup/import/inspection Actions remain unchanged.

The previous cleanup's five unresolved repositories have now narrowed to
**one**: `Taiyou-Readable-Folder-Test`, previously inaccessible or absent.
No deletion of that dataset was attempted. Do not confuse synthetic test
cleanup with validation or modification of actual production books.

## Verified private synthetic dataset cleanup, 7 December 2026

[PR #76](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/76) introduced a one-shot read-only HF dataset audit. Live run
[#47686176676](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47686176676)
found 10 exact historical synthetic candidates: 5 verified, 4 blocked, 1 inaccessible.

[PR #77](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/77) enabled verification-gated deletion only for exact known synthetic IDs. The live
[apply run #47686493163](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47686493163)
**succeeded**: 4 synthetic backup sources and 1 synthetic cloud-import dataset were deleted. 0 deletion errors, 0 protected deletions; 4 backup destinations still blocked by safe verification rules; the older readable-folder test dataset remained inaccessible/absent.

**Permanent production Hugging Face datasets** `Taiyous-Novels`,
`Taiyous-Manga`, `Taiyous-Novels-Backup` and unrelated
`AlphaAgent-Data` were explicitly excluded. Their contents were not
modified by this cleanup. The one-shot deletion workflows, helpers and
single-use offline tests were retired in merged [PR #84](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/84), while the permanent backup/import/inspection workflows remain. See
[the retirement inventory](HF_DISPOSABLE_DATASET_RETIREMENT_2026-12-06.md).

## Historical implementation checkpoint, 6 December 2026 (superseded for production execution)

[PR #74](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/74)
was merged as `185730ba6126d6d5c1c93a55af49b53100a07d28`.
Its final feature-branch CI
[#47557482990](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47557482990)
passed all five jobs on Linux/Windows Python 3.11/3.12 and a
dependency vulnerability audit. Post-merge `master` CI
[#47557599980](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47557599980)
also passed all five jobs. The patch updated the pinned `filelock`
dependency from a newly flagged vulnerable version to `4.3.3`.

**Implemented and code-tested, production execution not performed:**

- An **on-demand** GitHub workflow
  [`hf-fix-freewebnovel-titles.yml`](../.github/workflows/hf-fix-freewebnovel-titles.yml)
  checks the first 3 chapter titles from stored FreeWebNovel ZIP and EPUB
  title sources. A detected exact terminal ` | Free Web Novel` suffix
  triggers a **whole-book** consistency audit.
- Corrected title representations are the original ZIP's chapter manifest
  and TXT first lines, EPUB NCX TOC and XHTML chapter headings.
  Chapter bodies, immutable IDs, original book paths, cover assets and
  reader-owned metadata are preserved. Per-chapter hashes and inspection
  sidecar are updated, and existing source `metadata.size` is refreshed.
- `apply_changes=false` is the default. A deliberately enabled apply
  first independently backs up **each** original ZIP, EPUB, catalogue and
  existing inspection evidence in a separate private backup dataset,
  with per-file SHA-256 verification. Source writes use `parent_commit`
  and abort on concurrent updates.
- The feature rejects inconsistent/malformed original ZIP/EPUB archives,
  duplicate members, symlinks, invalid chapter checksums and unsupported
  producer layouts. Regression tests also cover XHTML-only contamination,
  full-book late-chapter corrections, private backup failure, source
  concurrency, idempotent replay and personal-state preservation.
- Actions output remains count-only: no private novel titles, filenames,
  IDs, chapter text, archives or credentials are published to public CI.

**Not performed at the 6 December checkpoint (superseded by the 20 December production evidence above):** no GitHub workflow dispatch against the actual
private production dataset, no production chapter-title preview,
no production book repair and no live, authenticated reader acceptance.
A green code CI run **does not prove** that the existing private
novels need or have received this repair. See the
[operation and recovery guide](FREEWEBNOVEL_CHAPTER_TITLES.md).

## Verified engineering and cleanup, 26 November 2026

The Controller's `master` was refreshed at
`157c5fea2d04f9d5c9b84e57d0a487ee0c0fa84e` before this
cleanup branch. At that SHA, the three engineering PRs
[#70](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/70),
[#71](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/71)
and [#72](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/72)
were merged. The full Linux/Windows Python 3.11/3.12 CI matrix and
dependency audit passed on every final PR commit; master CI
[#45836547381](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547381)
and release
[#45836668438](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836668438)
both passed. No Controller PRs remained open. Issues
[#46](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46)
and [#54](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54)
were both closed.

- **Implemented:** Canonical source-only publication statuses
  `Completed/Ongoing/Hiatus/Dropped` and verified aliases in
  parsing, guarded add-only metadata repair, unit tests and docs.
  Existing raw statuses and personal reader state are unchanged.
- **Implemented:** Validate an authentic EPUB2/EPUB3 OPF-declared
  cover or uniquely named companion image inside a downloaded novel
  ZIP; preview, verify and atomically link it with the novel import.
  Sidecar covers take precedence, and already-linked covers are not
  replaced. Missing genuine art is allowed.
- **Implemented and verified offline:** Retriever-shaped export
  manifest -> safe Controller bundle verification -> fake-HF preview,
  guarded batch apply, interrupted-batch retry and idempotent replay.
  Cover-tree symlinks and malformed items are rejected.
- **Live synthetic acceptance passed:** Private test-only import
  [#45836547414](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547414)
  verified 3 ZIPs, imported 3 novels plus 1 cover and independently
  checked private book bytes/cover/catalogue, then replayed with zero
  new commits. No private production data was accessed or modified.
- **Previously verified backup:** Synthetic `full-verified`
  [#45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800)
  backed up 6 objects and independently rehydrated/verified them.
  Remote-first [#45435388468](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45435388468)
  confirmed Xet-less LFS rejection and fail-fast handling.
- **Cleanup proposed on this branch:** Remove 3 now-consumed
  test-only workflow YAMLs, retaining 9 production and
  maintenance workflows, guarded synthetic Python harnesses,
  regression tests and historical run evidence. Confirm the
  cleanup PR and CI before treating deletion as merged.

**Outstanding live boundary:** No genuine exported Retriever ZIP
artefact was downloaded into the Controller test, no production HF
import or full snapshot was performed, and no browser/OAuth/device
acceptance of freshly imported novels was performed. The 26 November
Retriever bulk-download run
[#45833724138](https://github.com/RichardDaffern/Novel-Retriever/actions/runs/45833724138)
failed before acquisition because 17 new titles exceeded its
10-title-per-run limit. This is a Retriever workflow input constraint,
not evidence of Controller import failure.

Earlier 21–24 November proposal and baseline sections below are
**dated historical snapshots** and must never supersede this verified
status or a newer live audit.

## Dated follow-up: 23 November 2026 (proposed test-only acceptance)

After refreshing remote `master` at `d021faae16668fb8555df8c79293c2af2b75b1ba`
(no open PRs at the start of this follow-up, latest master CI and release
successful), a feature branch adds a **tenth**, guarded
`hf-disposable-backup-acceptance.yml` workflow and synthetic integration
harness. It consumes `HF_DISPOSABLE_TEST_TOKEN`, creates new isolated
private synthetic datasets, tests partial-copy recovery, identity validation,
idempotent rerun and independent SHA-256 read-back. The tests never use the
production source and do not delete the disposable datasets.

This is **proposed code and test infrastructure**, NOT live-HF acceptance
evidence. After merging, inspect the exact Actions run's conclusion, job
steps and allowlisted numeric summary, then update the evidence record.
If the token is unavailable, scoped to an environment, or lacks private
dataset creation permission, report the test as **blocked**, not passed.
All previous historical baseline observations below remain dated evidence,
not statements of the latest live GitHub state.

## Dated backup safety change: 24 November 2026 (proposed until merged)

The latest baseline checked for this work was `master`
`9cfb59b3cbb42f8a2cb993948952dee12698d1c0`. A targeted
safety change makes the remote-first backup and its read-only readiness
scan reject source LFS objects lacking an Xet hash **before** any
destination commit. Pinned `huggingface_hub==1.33.0` requires this hash
for cross-repository LFS duplication, even if a SHA-256 is available for
remote identity verification. The existing explicit `full-verified`
mode remains available. No production data changes are part of this
code change. This statement is proposed implementation, not evidence
that the live synthetic acceptance completed successfully.

## 24 November 2026: proposed full-verified disposable test

After the fail-fast remote-copy safety change merged on `master` at
`479eaed89e085e1fc5745db1a211a64363cd1177`, a separate test-only
workflow has been proposed for the already implemented explicit
`full-verified` backup path. It uses only `HF_DISPOSABLE_TEST_TOKEN` and
separate private synthetic datasets; it does not write to production. An
independent byte-and-manifest verification stage is included. **A planned
or CI-passing test is not a successful live acceptance test.** Confirm
the exact post-merge Actions run and its numeric verification metrics.

## Confirmed live synthetic HF backup acceptance: 24 November 2026

Fresh `master` at
`e5efbf20dc63de60874ee1457c040b380aafeeca` contains the
fail-fast remote-copy safeguard and separate full-verified synthetic
acceptance workflow. Master CI run
[#45436985001](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436985001)
and the code release workflow
[#45437129077](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45437129077)
both concluded `success`. There were no production dataset mutations.

**Live synthetic results:**
- Remote-first test
  [#45435388468](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45435388468)
  failed with two LFS files lacking Xet and the exact expected pinned-Hub
  cross-repository duplication error. Do **not** certify remote-first for
  this object class.
- Remote-first and read-only readiness now reject such LFS files before
  copying, delivered in
  [PR #67](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/67)
  at `479eaed89e085e1fc5745db1a211a64363cd1177`.
- Explicit full-verified test
  [#45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800)
  concluded **success**, with 6 source objects, 1 verified private snapshot,
  1 completed independent per-object byte/SHA-256 and manifest recovery check.
  The source revision was unchanged. This proves synthetic live acceptance,
  not that a production backup exists or a production restore was exercised.

**Historical 24 November observation (superseded on 7 December):** at that time the disposable datasets were retained for inspection. Nine proven synthetic datasets were subsequently deleted by exact-target verified cleanup. This older statement must not be used as a current dataset inventory.

## Historical repository baseline, 21 November 2026 (superseded)

| Item | Verified state at baseline |
| --- | --- |
| Repository | `AdityaSreevatsaK/Taiyou-Novels-Storage-Controller` |
| Visibility / default branch | Public / `master` |
| Baseline commit | [`a40c011`](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/commit/a40c01173df425aa94c445e7e221fd61f8e7fb34) |
| Code version at baseline | `0.1.0` (`VERSION`; first formal release tag `v0.1.0`) |
| Remote branches | `master` only |
| Open pull requests | None at audit start |
| Open tracked issues | [#46 publication-status taxonomy](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46), [#54 embedded cover extraction](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54) |
| Local working tree | Not available to this remote GitHub audit. Its cleanliness must not be inferred; inspect `git status` in any local checkout. |
| Private Hugging Face production data | **Not inspected or changed during this documentation review.** |

The repository tree contains one root `AGENTS.md` and no nested agent instruction files at this baseline. Agents must search again because nested instructions may be added later.

## Historical implementation history through 21 November 2026

The most recent relevant merged changes, in reverse chronological order:

| PR / commit | Delivered change | Current interpretation |
| --- | --- | --- |
| [#59](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/59) | Consistent concise Windows command and GitHub Actions output | Implemented; retain the START / counts / END contract |
| [#58](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/58) | Read-only live remote-backup readiness check | Implemented; readiness is not a completed backup |
| [#57](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/57) | Cloud-only import of completed Novel-Retriever bundles | Implemented; requires a completed, manifest-verified export |
| [#56](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/56) | Remote-first private snapshots with cryptographic object identity; explicit full-verified fallback | Implemented; region/copy limitations remain |
| [#55](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/55) | Multi-novel atomic upload batches and discovery of matching local covers | At this 21 November milestone only supplied local `covers/` files; subsequently embedded ZIP/EPUB cover extraction was delivered by PR #71 |
| [#53](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/53) | Retired the completed one-time 104-cover repair workflow | Historical workflow is not runnable |
| [#52](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/52) | Recovered and verified 104 missing covers | One-time production repair completed; reusable cover importer remains |
| [#50](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/50) | Recognised rigorously verified EPUB-only chapters during inspection | Implemented; strict evidence requirements remain |
| [#49](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/49) | Distinguished optional source URLs from missing title/author metadata | Implemented; do not flag a valid book solely for having no source URL |

Earlier milestone: the readable-folder migration completed on 14 November 2026 (89/89 folders, zero conflicts, independent read-only verification); its one-shot production Actions were retired. See [the historical verification record](POST_MIGRATION_VERIFICATION_2026-11-14.md).

## Capability ledger (refreshed 21 December 2026)

| Capability | State | Evidence / boundary |
| --- | --- | --- |
| Private HF novel catalogue and immutable 24-hex book IDs | **Implemented** | `core.py`, `paths.py`, upload and path tests; catalogue schema v1 |
| Legacy and readable novel folders | **Implemented** | `paths.py`, migration tests; both path forms remain supported |
| Local ZIP validation, smart reconciliation, duplicate/edition checks and revision-guarded upload | **Implemented** | `upload.py`, `local_dedupe.py`, tests; multi-batch writes are atomic per commit, not globally |
| Multi-novel batch upload (default 10) and automatic matching of local sidecar covers | **Implemented, bounded** | `bulk_batch.py`, `upload.py`; bounded commits, local `covers/` matching and embedded-cover extraction |
| Extract a genuine verified embedded ZIP/EPUB cover into `coverPath` in the same bulk upload | **Implemented; issue #54 closed** | `embedded_covers.py`, `upload.py`, `tests/test_embedded_covers.py`, merged PR #71; no guessed art or overwrite of existing link |
| Manifest-based standalone cover import, explicit-ID cross-source matching and guarded cover batches | **Implemented** | `covers.py`, `cover_batches.py`, cover tests and `hf-upload-covers-artifact.yml` |
| One-time recovery of 104 standalone covers | **Completed historical operation** | PR #52 verified 104/104; temporary workflow retired by PR #53 |
| Quick / manifest / deep read-only inspection, chapter and cover evidence, health reports | **Implemented** | `inspection.py`, `inspection_cli.py`, `inspection_manifest.py`, `inspection_cache.py`; each mode provides a different evidence level |
| Local inspection-cache cleanup | **Implemented, local-only** | `inspection_cleanup.py`, `17_cleanup_inspection_downloads.cmd`; never deletes HF cloud objects |
| Source metadata audit, researched JSON import, review, preview and catalogue-only repair | **Implemented, constrained** | `metadata_repair.py`, `metadata_batch.py`; only missing allowlisted fields, identity/revision bound |
| Canonical `Hiatus` / `Dropped` publication statuses and aliases | **Implemented; issue #46 closed** | Merged PR #70, metadata parser/validator tests; source publication and personal reading progress remain distinct |
| Historical genre/source-field repair from old Retriever artifacts | **Implemented, specialised** | `genre_repair.py`, `hf-restore-genres.yml`; artifact retention and source evidence limit recovery |
| Completed Novel-Retriever cloud import | **Implemented** | `cloud_import.py`, `hf-cloud-import.yml`; SHA-256 manifest, preview-first, explicit apply. Successful **synthetic** private import #45836547414, not a real production import |
| FreeWebNovel suffix audit and private title-only correction | **Production applied; follow-up screening verified** | `freewebnovel_titles.py`, `hf-fix-freewebnovel-titles.yml`, PR #74; see dated evidence in the maintenance guide |
| Remote-first and full-verified private backup | **Implemented** | `remote_backup.py`, `actions.py`, `hf-private-backup.yml`; read-only readiness does not prove a future copy will succeed |
| Read-only readiness and count-only private reports | **Implemented** | `cloud_readiness.py`, `hf-live-readiness.yml`, `hf-private-reports.yml` |
| Full clear of the HF repository itself | **Removed / forbidden** | Repository deletion is not a supported feature. The remaining guarded local reset clears only the `data/` content tree after a verified local backup and typed confirmations |
| Full `data/` content reset | **Implemented, highly destructive and local-only** | `reset.py`, `11_clear_hf_data.cmd`; no GitHub Action |
| Single-novel restore and delete commands | **Not implemented** | `08_restore_novel.cmd` and `09_delete_novel.cmd` are explicit placeholders |
| Automatic full restore | **Not implemented** | A private snapshot/receipt is not a restore implementation |
| Concise, privacy-filtered command and Action summaries | **Implemented** | `console_summary.py`, `github_output.py`, `console_output.bat`, output tests |

## Active GitHub Actions at 21 December 2026

The repository tree and workflow inventory test confirm these **ten** active YAML files:

- `ci.yml`: Windows/Ubuntu × Python 3.11/3.12 offline tests, dependency validation and vulnerability audit.
- `hf-inspect.yml`: read-only private library inspection.
- `hf-live-readiness.yml`: read-only remote backup readiness.
- `hf-private-backup.yml`: private remote-first or full-verified snapshot.
- `hf-private-reports.yml`: private inventory/conflict report export.
- `hf-cloud-import.yml`: completed Novel-Retriever export import.
- `hf-upload-covers-artifact.yml`: cover artifact preview and optional apply.
- `hf-restore-genres.yml`: historical source-field recovery.
- `hf-fix-freewebnovel-titles.yml`: manual first-three-title preview and whole-book title-only repair with separate private backup.
- `release.yml`: code-only version/tag/release after green master CI.

Retired migration, one-time backup verification, one-time cover recovery and branch-pruning workflows are not active. Confirm actual files in `.github/workflows/` before dispatching anything.

**Historical branch-gate finding, 21 November:** three private-HF workflows then lacked explicit master/repository guards and disabled persisted checkout credentials. The fix is since merged; the **current** gated workflow inventory is enforced by `tests/test_github_workflow_cleanup.py`. Do not mistake this historical deficiency for an open vulnerability.

## Outstanding work and limitations

1. [Issue #54](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54) and [issue #46](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46) are **closed**, after merged PRs #71 and #70 respectively. These requirements are no longer outstanding.
2. A genuine completed Retriever artefact → production HF import → authenticated Reader acceptance has **not** been established by the synthetic import test.
3. Verify the actual server-side HF copy path for the relevant storage regions/object types before relying on remote-first backups; readiness is metadata-only.
4. A live authenticated browser acceptance across multiple migrated books, cover display, ZIP download, offline cache and progress on multiple devices was not part of the 14 November migration audit. This belongs to the separate Reader project.
5. No automatic full restore or per-book restore/delete is available.
6. The Actions concurrency group cannot serialize local scripts, Reader writes or other repositories.

## Operator-reported local cache cleanup

The owner reported a completed local cleanup of **700 owned inspection-cache files** and **208 legacy shared-cache entries**, with zero matching entries remaining and no Hugging Face cloud deletion. The approximate reclaim estimate is not guaranteed physical disk recovery because shared cache objects may have other references. Treat this as an operator-reported historical result, not a live cache count.

## Evidence and safety boundary

The **7 December documentation review** inspected public repository source/tests, workflow inventory, CI, current PRs and issues, and already recorded historical private synthetic HF acceptance/cleanup evidence. It did **not** inspect current production HF catalogue contents, read a local working tree or perform any new production mutation. Current source and tests must be re-read before implementation decisions.
