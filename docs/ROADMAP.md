# Roadmap and engineering priorities

**Reviewed 21 December 2026** against Controller `master` `512e95f9f36b346100aae940ee531e1070c20f59`, repository issues, workflow inventory and relevant tests. This is a planning document, **not authorisation for production HF mutation**. Recheck live GitHub state and the separate Reader/Retriever contracts for any future work.

## Delivered and verified in code

- Private HF catalogue v1 with immutable 24-hex IDs, stable catalogue-declared paths and both readable and legacy folder support. The production readable-folder migration completed **14 November 2026**; one-shot Actions were retired.
- Validated ZIP/EPUB uploads with local deduplication and conflict blocking, bounded per-commit multi-novel batches, preview and guarded apply. Genuine image sidecars and OPF-declared/standalone ZIP or EPUB covers can be attached atomically without overwriting existing links. [PR #71](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/71) closed [issue #54](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/54).
- Source metadata discovery, reviewed additive metadata repair, historical genre restoration and canonical `Completed`, `Ongoing`, `Hiatus`, `Dropped` publication statuses. [PR #70](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/70) closed [issue #46](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/issues/46). **Reading status and publication status are different.**
- Quick/manifest/deep inspection with chapter and cover evidence, source-revision pinning, ignored private reports, bounded caches and opt-in local inspection-cache cleanup.
- Manual cloud import of completed Novel-Retriever bundles with manifest SHA-256 checks. Manual private `remote-first` or explicitly chosen `full-verified` backups, read-only readiness and private reporting.
- Manual [FreeWebNovel title repair](FREEWEBNOVEL_CHAPTER_TITLES.md) scans the first three titles, audits each triggered whole novel and updates only chapter title representations after explicit opt-in and private per-book backups. [PR #74](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/74); production apply and follow-up screening were verified on 20 December, but this does **not** fix future Retriever downloads or establish exhaustive post-write verification. See the linked maintenance guide.
- Python 3.11/3.12 CI on Windows and Linux, dependency vulnerability audit, privacy-filtered GitHub logs and Windows START/counts/END summaries.

**Evidence boundaries:** [synthetic cloud import #45836547414](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547414) imported three synthetic books and one cover to a private disposable dataset with independent read-back and idempotent replay. [Synthetic full-verified backup #45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800) verified private snapshot recovery bytes. The 7 December [cleanup record](HF_DISPOSABLE_DATASET_RETIREMENT_2026-12-06.md) confirms deletion of nine synthetic test datasets, **not production data**. Code/CI and synthetic tests are not proof of a live production import, backup restore or successful cross-device Reader display.

## Proposed priorities

| Priority | Work | Acceptance boundary | State |
| --- | --- | --- | --- |
| P0 | Safeguard private source, catalogue and personal state during all changes | No token or private content in public logs; immutable IDs; review/backup/revision guards; cross-platform CI | Ongoing invariant |
| P1 | Close remaining cross-repository live-acceptance gaps | Verify real completed Retriever artefact → approved private import → authenticated Reader display separately, with operator authorisation | **Not performed** by synthetic tests |
| P1 | Improve safe failure injection and retry evidence for HF writers | Network interruption, uncertain commit, stale source, partial batch, quota/Xet compatibility; isolated test datasets only | Partly tested offline and live synthetically; targeted expansion |
| P1 | Keep source and Reader field contracts synchronised | Independent fixtures and tests for publication state, covers, sidecars, progress and unknown app-owned fields | Ongoing maintenance |
| P1 | Continue documentation and workflow hygiene | Link checks, dated state refresh, no orphaned temporary Actions, accurate source/CI evidence | Ongoing maintenance |
| P2 | Rehearse *read-only* recoverability of current production backup | Separate explicit authorisation, pinned SHA, independent byte/hash verification and isolated restoration destination, never a production overwrite | Not automatically implemented |
| P2 | Evaluate safe single-novel restore/delete designs | Per-book identity, backup, consent, revision conflict and personal-state impact; no broad destructive shortcuts | **Not implemented**; `08_restore_novel.cmd` and `09_delete_novel.cmd` remain placeholders |
| P2 | Improve title-repair progress and optional exhaustive read-only verification | Count-only intermediate progress, no private identifiers; audit later chapters independently; preserve preview, private backups and sequential revision guards | Planned, not implemented |
| P2 | Optimise larger-catalogue inspection and caching | Instrument measured memory, disk, Xet, API limits; preserve quick/manifest/deep evidence distinctions | Continuous improvement |
| P3 | Consider optional scheduling only when requested | Least-privilege credentials, opt-in previews and no unattended production writes | Idea, not implemented |

**No Controller GitHub issues or PRs were open at this review baseline.** That is a dated observation, not a statement about future work or the separate Retriever/Reader projects.

## Known limitations and deferred functionality

1. No automatic full-library restore, working single-novel restore/delete launcher, global HF transaction, distributed lock, server component or general scheduler exists.
2. HF's `CommitOperationCopy` may reject LFS objects without an Xet hash. The remote-first path fails closed; the full-verified mode is **explicit**, never an automatic silent fallback. Readiness-only results are not a successful backup.
3. The Reader's OAuth, browsing, chapter formatting, tag/progress synchronisation and Cloudflare deployment are separate from this Controller. A storage commit is not proof the reader refreshed correctly.
4. The Novel-Retriever owns source downloads and future FreeWebNovel extraction fixes. The Controller repairs *already stored* chapter-title labels only and has strict source/layout gates.
5. The local `11_clear_hf_data.cmd` can clear the private HF `data/` tree only after a complete verified local backup and typed confirmations. **Production HF repository deletion is unsupported.** Retired one-shot synthetic-dataset cleanup tools must not be reused against production.
6. The historical `Taiyou-Readable-Folder-Test` was inaccessible/absent during the 7 December cleanup and was **not deleted**. Verify its existence and contents independently before any further cleanup.

## Maintenance checklist

Before implementing a proposed improvement, refresh `master`, issue/PR state and exact workflow files; read [AGENTS.md](../AGENTS.md), [CONTRIBUTING.md](../CONTRIBUTING.md), the [agent playbook](AI_AGENT_PLAYBOOK.md) and [project state](PROJECT_STATE.md). Require synthetic and adversarial regression tests, exact passing CI, documented recovery boundaries, and separate evidence for any production application.
