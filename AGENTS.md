# AGENTS.md: Taiyou Novels Storage Controller

**Last reviewed:** 21 December 2026 (remote `master` baseline `0321123673c9bc76b5932455b54cf88635fa3ddd`; revalidate before use). **Repository:** `AdityaSreevatsaK/Taiyou-Novels-Storage-Controller`. **Primary branch:** `master`. **Purpose:** dependable Windows-first management of a **PRIVATE** Hugging Face novel dataset, with guarded local operations and limited manual GitHub Actions.

> This file is the **current agent entry point**, not a substitute for reading code/tests. The former detailed handbook is preserved at [docs/archive/AGENTS_PRE_2026-11-21.md](docs/archive/AGENTS_PRE_2026-11-21.md) for history. It contains some obsolete features and paths; **do not** execute old workflow procedures based on that archive.

## Read this first

| Question | Current guide |
| --- | --- |
| Why does this project exist, and how did decisions evolve? | [Vision, original brainstorming and history](docs/PROJECT_VISION_AND_HISTORY.md) |
| What is the runtime architecture, data contract and code map? | [Architecture and technical contracts](docs/ARCHITECTURE.md) |
| What must an autonomous coding agent do and verify? | [AI agent playbook](docs/AI_AGENT_PLAYBOOK.md) |
| What failures created the safeguards? | [Failure register and lessons](docs/FAILURES_AND_LESSONS.md) |
| How is it run, secured, tested and deployed? | [Operations and deployment](docs/OPERATIONS_AND_DEPLOYMENT.md) |
| What is implemented versus future proposal? | [Roadmap](docs/ROADMAP.md) |
| What was verified in the latest repository audit? | [Dated project-state snapshot](docs/PROJECT_STATE.md), which MUST be refreshed against live GitHub state before use |
| Exact command behaviour and maintenance procedures? | [Documentation index](docs/README.md), [User guide](docs/USER_GUIDE.md), [Safety](docs/SAFETY_AND_RECOVERY.md), [Actions](docs/GITHUB_ACTIONS.md) |
| How do human maintainers propose and test changes? | [Contributing](CONTRIBUTING.md) |
| Required console and GitHub logging style? | [Output conventions](docs/OUTPUT_CONVENTIONS.md) |

**Authority order:** latest explicit user instruction; verified current source/tests and cross-repo runtime contract; current operational guides; historical notes. Never rely on a historical count, plan or mock CI result as proof of the present private HF dataset.

## Mission and boundaries

- **Owns:** prepared novel ZIP/EPUB ingestion, immutable IDs, catalogue reconciliation, covers, private metadata recovery, verified private snapshots, read-only inspection, safe cache cleanup and local Windows command UX.
- **Does not own:** chapter acquisition/scraping (separate `RichardDaffern/Novel-Retriever`), Reader UX/OAuth/Cloudflare deployment (separate `Taiyous-Novel-Library`), or manga-specific data models.
- **Production source:** `AdityaSreevatsaK/Taiyous-Novels`, a **private HF dataset**, not a public code repo or HF Space.
- **Public code:** MIT-licensed repository, but private novels, covers, personal notes, catalogue exports, detailed reports and credentials must **never** be published.
- **Current catalogue:** `data/library.json` with `{"version": 1, "books": [...]}`. Book IDs are immutable 24-character lowercase hex strings; the Reader may own additional metadata keys.
- **Current folders:** readable `data/novels/<id> - <sanitised title>/` and legacy `data/novels/<id>/` are both supported. Use the **stored** book `epubPath`/`archivePath`/`coverPath`; never reconstruct existing paths from the current title. The 14 November 2026 production migration is finished and its one-shot Actions are retired.

## Hard safety invariants

1. **Never test production mutations.** Offline CI uses synthetic fake HF clients. Separately authorised live HF acceptance may use an isolated pre-created **or run-specific newly created** private synthetic dataset with narrowly scoped test credentials, never production as a fixture. Keep production untouched for code/documentation tasks.
2. **Fail closed:** refuse public/inaccessible/ambiguous datasets, malformed or orphaned catalogues, stale revisions, identity conflicts and uncertain remote commit results.
3. **Preview before write:** preserve explicit approval, current-revision/`parent_commit` guards, local content hash checks, bounded batches and safe resume after partial commits. A preview is **not** a successful upload.
4. **Keep reader data:** preserve IDs, progress, personal tags, ratings, notes, reviews, comments, collections, existing valid source genres/status and unknown app-owned fields. Do not conflate "source novel completed" with "finished reading".
5. **Archive/content integrity:** validate ZIP CRC, entry count/expanded-size limits, EPUB structure, image decoding and safe paths. `UNCHANGED` requires proof for all relevant ZIP, EPUB, metadata and remote references, not a single digest.
6. **No unsafe deletion:** deleting the Hugging Face repository itself is forbidden and is not implemented. `08_restore_novel.cmd` and `09_delete_novel.cmd` remain **nonworking placeholders**. The only remaining destructive reset is guarded **local** `11_clear_hf_data.cmd`, which clears the `data/` content tree only after a complete verified local backup, private-target/revision checks and multiple typed confirmations. Never recreate a repository-delete operation or a GitHub Action that clears production.
7. **Public GitHub logs are privacy-sensitive:** no novel title, book ID, source URL, ZIP/EPUB payload, personal record, private path, full report, token or raw exception. Use `taiyou_storage.github_output`, fixed numeric allowlists and `GITHUB_STEP_SUMMARY`.
8. **Local command output is concise:** `console_output.bat` and `console_summary.py` provide START, labelled counts/report, and explicit END state; detailed records go in ignored `reports/` or optional verbose mode. Never suppress warnings, approvals or non-zero exit status.
9. **No boundary crossing:** if Reader or Retriever contract changes are needed, inspect/coordinate those repositories explicitly. This repository does not deploy them.

## Current code map

| Layer | Files | Current responsibility |
| --- | --- | --- |
| HF schema, catalogue validation and identity | `core.py`, `paths.py` | Private dataset v1 catalogue, immutable IDs, legacy/readable paths |
| ZIP/EPUB upload planning and commit | `upload.py`, `bulk_batch.py`, `local_dedupe.py`, `embedded_covers.py` | Validated imports, up to 10 novel batch commits, local deduplication, sidecar and genuine OPF/ZIP embedded cover discovery |
| Standalone cover packages and commits | `covers.py`, `cover_batches.py` | Manifest parsing, unique identity matching, image validation and bounded/resumable cover batches |
| Download and basic catalogue CLI | `downloads.py`, `cli.py` | Original ZIP export, list/conflict/sync and catalogue backup |
| Inspection and evidence cache | `inspection.py`, `inspection_cli.py`, `inspection_manifest.py`, `inspection_cache.py` | Revision-pinned quick/manifest/deep checks, chapter/cover/integrity reports and cache |
| Inspection entry points and cleanup | `github_checks.py`, `inspection_cleanup.py`, `manifest_backfill.py` | Count-only Action checks, local reports, local-only cache cleanup and optional sidecar backfill |
| Private backup and cloud workflows | `actions.py`, `remote_backup.py`, `cloud_readiness.py`, `cloud_import.py` | Private report/snapshot, read-only readiness and completed Retriever bundle verification |
| Source metadata research and repair | `metadata_repair.py`, `metadata_batch.py`, `metadata_source.py`, `genre_repair.py`, `freewebnovel_titles.py` | Additive source-field discovery, four-state publication status, guarded catalogue repair, historical artifact recovery and manual title-only chapter repair |
| Local destructive maintenance | `reset.py` | Backup-first clear of the HF `data/` tree only; never repository deletion |
| Output and privacy boundary | `console_summary.py`, `github_output.py`, root `console_output.bat` | Concise local output and allowlisted public Action summaries |
| Historical folder migration | `migrate_folders.py`, `migrate_production.py`, `scripts/verify_disposable_folder_migration.py` | Retained implementation/test history; one-shot production Actions are retired |
| User entry points | `00_storage_menu.cmd`, numbered `01`-`18` launchers | Windows frontends; 08/09 are placeholders |
| Tests and automation | `tests/`, `.github/workflows/`, `requirements.txt`, `constraints.txt` | Offline regression, workflow safety and dependency constraints |

The map is a starting point, not a guarantee that a module still owns the same behaviour. Inspect the current file, imports/call sites, tests and active workflow before editing.
## Mandatory dynamic project-state refresh

**Do this at the start of every substantial task and again before merge.** Never begin from a previous AI summary, this document's dated state, an old PR description or an archived runbook alone.

1. **Find all applicable instructions.** Read this root file and search the target tree for nested `AGENTS.md` files (for example `git ls-files '*AGENTS.md'` and a filesystem search). Follow the closest instructions for every file being changed.
2. **Establish the actual Git state.** In a local checkout, inspect:
   ```powershell
   git status --short --branch
   git branch --show-current
   git rev-parse HEAD
   git remote -v
   git log -20 --date=short --pretty=format:"%h %ad %d %s"
   git diff --stat
   git diff
   git diff --cached --stat
   ```
   Compare local HEAD with the live default-branch SHA (for example `git ls-remote origin refs/heads/master` or the GitHub repository/branch API). Do not discard, overwrite, stash or rebase an unexplained dirty tree. If no local checkout is available, say so explicitly and inspect remote GitHub refs/commits instead; never invent a local `git status`.
3. **Refresh collaboration state.** Inspect current remote branches, recent commits and changed files, open PRs (including their head/base SHAs and CI conclusions), open issues and recent merged PRs relevant to the task. Confirm the default branch and exact current SHA. A historical branch name or PR summary is not proof it still exists.
4. **Inspect the implementation, not just docs.** Read the actual source modules, configuration, dependencies, launchers, active workflow YAML and relevant tests. Search call sites and consumers. For integrations, inspect the current producer and consumer contracts in the other repository when authorised.
5. **Reconcile evidence and classify state.** Label every relevant capability as:
   - **Implemented:** current source exists and relevant tests cover it; separately state whether it has live integration evidence.
   - **Partially implemented:** some path exists but an acceptance requirement, platform, data format or integration remains missing.
   - **Planned:** issue, proposal or documentation only; no production implementation.
   - **Deprecated/retired:** removed or explicitly disabled; do not invoke or describe as available.
   - **Historical:** completed one-off operation or dated evidence; never treat as a reusable current workflow.
   Distinguish code existence, test coverage, successful CI, live synthetic acceptance and production application. These are different claims.
6. **Resolve contradictions before changing code.** Current owner instructions define intent; current source/tests and active runtime contracts define implementation. Use Git history and prior discussions to recover rationale, not to override present evidence. If docs conflict with code, determine whether the code is wrong or the docs are stale, then fix the correct layer.
7. **Refresh the state ledger when needed.** Update [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md) when features, issues, active workflows, repository structure, integrations or verification state change. Record the exact SHA/date and evidence. Keep the snapshot explicitly dated and instruct later agents to re-check it; do not attempt to make a manually maintained snapshot look live.
8. **Re-check before merge.** Review `git status`, full diff, changed-file list, current base/head SHAs, open review threads and exact CI job conclusions. Repeat state checks if the base branch moved. Never report a queued run as passed or a merged code change as a production HF write.

If a task is only a quick factual question, do not perform the entire audit. This mandatory refresh applies before substantial investigation, implementation, migration, deployment, data repair or destructive work.

## Agent working contract

1. Read the relevant docs and the latest target code, tests and current PR/branch state. Identify desired behaviour, safety invariants and accepted constraints.
2. Use a fresh feature branch from the exact `master` head. Make a scoped, reviewable change, not a rewritten architecture by default.
3. Add tests for normal, negative, ambiguous, stale revision, partial-success and failure paths. No production HF access in CI.
4. Run `py -m pip check`, `py -m compileall -q taiyou_storage tests` and `py -m unittest discover -s tests -q`. CI must pass on Windows and Ubuntu with Python 3.11/3.12 and dependency vulnerability checks.
5. Validate the exact PR head and completed CI job conclusions before merge. Do not equate "queued" or "started" with "passed".
6. Document affected user commands, data contracts, workflows, risks and runbooks in the same change. Follow [CONTRIBUTING.md](CONTRIBUTING.md), including scope, public-data restrictions and the README/docs/agent/changelog consistency checks. Prefer linking to one current source rather than duplicating stale instructions.
7. Keep PR titles and descriptions in **Markdown**, with test evidence, security implications and honest boundaries between code merged versus live HF applied.
8. Do not tag/release unless version/change notes and the code-only release process in [Releasing](docs/RELEASING.md) require it.

See the full [AI Agent Playbook](docs/AI_AGENT_PLAYBOOK.md) for investigative, implementation, validation, PR and future-session handover procedures.

## Current limitations agents must not disguise

- Restore single novel and delete single novel launchers are placeholders. Automatic full restore does not exist.
- Atomicity is **per HF commit**, not across an entire multi-batch upload. Resumption must reconcile earlier successes.
- GitHub's workflow concurrency is **not** a global lock against local scripts, reader or other clients.
- A remote-first backup readiness scan is **not** proof that an actual server-side copy can succeed. Cryptographic verification is mandatory for completed snapshots; no automatic fallback to downloading.
- Quick/manifest inspections give **limited evidence**; only deep inspection checks the relevant file bytes.
- This repository does not operate a continuously deployed service. GitHub Actions and the separate Cloudflare Reader are different systems.
- The historical folder migration has already completed. Its one-shot Actions are retired; never re-run its apply steps merely for verification.
- Bulk upload already extracts genuine validated EPUB/ZIP embedded covers when no matching local sidecar exists. Missing/ambiguous art is never guessed, and an existing linked cover is never silently replaced (merged [PR #71](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/71)).
- The metadata repair/parser already supports canonical `Completed`, `Ongoing`, `Hiatus` and `Dropped` with verified aliases, independently from personal reading status (merged [PR #70](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/pull/70)).
- Source title maintenance is explicit and manual: [FreeWebNovel title suffix correction](docs/FREEWEBNOVEL_CHAPTER_TITLES.md). The default preview is read-only; apply requires private independently verified per-book backups and source parent-revision checks. The 20 December production repair and post-repair screening are verified in the linked guide; exhaustive independent re-audit and Reader acceptance are not.
- Live synthetic tests proved private full-verified backup and a three-novel cloud import, **not** production backup/import or Reader visibility. One-off synthetic datasets and temporary deletion Actions were retired after 9 byte/provenance-verified dataset removals (7 December 2026). The inaccessible/absent `Taiyou-Readable-Folder-Test` was not removed. See [the dated cleanup record](docs/HF_DISPOSABLE_DATASET_RETIREMENT_2026-12-06.md).
- A synthetic/CI test pass is not a real production HF write validation, and a code merge is not a live dataset update.

## Standing Actions housekeeping and zero-cost policy

Before material work and at handover, review live workflow files, paginated run and artefact inventories, caches and retention settings where authorised. Record actual counts/bytes, verified deletions, protected evidence, and any inaccessible endpoints; unknown is not zero. Prefer no uploads or persistent caches. Where a new non-sensitive artefact is justified, use 1 day for routine CI, 7 days for diagnostics or deployment handoffs, and longer only with a documented recovery/consumer requirement. Never publish private novel content or reports. Preserve required checks, security schedules, release tags and recovery/incident evidence; retire only confirmed obsolete workflow definitions and runs after checking references and active consumers. Never cancel in-flight private HF writes. No paid runners, storage purchases, extra credentials or recurring cleanup jobs without a demonstrated need and owner authority. Follow the [Actions housekeeping runbook](docs/GITHUB_ACTIONS.md#actions-housekeeping-and-retention) and standing coordination requirement.

## Standing coordination responsibility

After every material project change, reconcile the authorised private engineering coordination registry, project passport and relevant dependency/contract pointers before closing the task. Record the observed source ref, exact PR/CI or operational evidence, status, risks, compatibility and next action; use a separate reviewed coordination PR and its own CI. Read its current rules and preserve concurrent agents' records. If access or validation is unavailable, report the blocker and pending work, never claim synchronisation. Routine generated updates alone do not require a curated change. Keep private coordination links, policy, credentials and sensitive evidence out of this public repository. No extra privileges, background polling or production HF operations are implied.

## Privacy and documentation upkeep

Only commit **synthetic** examples to the public repo. Store real local metadata/audit reports in Git-ignored directories, and detailed remote reports in separate **private** storage. Do not paste credentials or unredacted HF errors into PRs or public CI.

Before finishing a task, update whichever of these living docs changed: [Architecture](docs/ARCHITECTURE.md), [Vision/history](docs/PROJECT_VISION_AND_HISTORY.md), [Incidents](docs/FAILURES_AND_LESSONS.md), [Operations](docs/OPERATIONS_AND_DEPLOYMENT.md), [Roadmap](docs/ROADMAP.md), and relevant feature guides. Record actual evidence (commit SHA, exact CI conclusion, executed synthetic/live test type). Archive historical material rather than silently deleting unique decisions.

**Final rule:** source and current tests define existing behaviour; these docs preserve why it exists and how to extend it safely.
