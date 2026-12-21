# Contributing to Taiyou Novels Storage Controller

This is a **public, MIT-licensed Python code repository** for a separate **private Hugging Face novel dataset**. Contributions must contain **code, synthetic fixtures and documentation only**. Real novels, chapter text, metadata exports, covers, personal reading records, tokens and private runner logs are **not** part of the public code licence.

## Start here

Read [AGENTS.md](AGENTS.md), the [architecture](docs/ARCHITECTURE.md), [AI agent playbook](docs/AI_AGENT_PLAYBOOK.md), [safety and recovery](docs/SAFETY_AND_RECOVERY.md), and [documentation index](docs/README.md). For a change touching the Novel-Retriever or Personal Library, inspect that repository's current contracts rather than assuming the Controller owns scraping, OAuth, Reader UX or deployment.

The primary branch is `master`. Before contributing, check its exact SHA, open PRs/issues, any applicable nested `AGENTS.md`, relevant workflows and the current implementation. [Project state](docs/PROJECT_STATE.md) is a **dated audit record**, not a live status service. Historical files under `docs/archive/` are not operating instructions.

## Local development and tests

Use Python **3.11 or 3.12**. From the repository root:

```powershell
py -m pip install -r requirements.txt
py -m pip check
py -m compileall -q taiyou_storage tests
py -m unittest discover -s tests -q
```

The root README covers Windows launchers. Keep the Python implementation cross-platform; quote Windows paths, preserve exit codes, and keep the privacy-safe numeric summaries. Do not add live HF requests to the offline test suite. GitHub CI checks **Windows and Ubuntu on both supported Python versions**, plus a dependency vulnerability audit.

When a real HF transport property cannot be validated with fakes, use a **separately authorised, synthetic-only, private dataset acceptance** with a dedicated fine-grained token and explicit, exact-target cleanup gates. Never target production as a test fixture. CI success is **not** evidence of a production dataset write.

## PR expectations

1. Create a scoped branch from current `master`, explain the bug or contract, and keep changes reviewable.
2. Add regression tests for normal, malformed/ambiguous, stale-revision and interrupted/partial-commit scenarios. Test privacy and personal-state preservation where relevant.
3. Preserve stable 24-hex novel IDs; catalogue-owned EPUB, ZIP and cover paths; unknown Reader-owned fields; and the distinction between source publication status and personal reading status. Never guess real cover art or change chapter prose during title-only repairs.
4. For any HF mutation, require an explicit reviewed preview, appropriate private backup, strict source identity, optimistic revision/parent-commit checks, bounded writes and a safe retry story. Do not add production dataset deletion or unattended reset actions.
5. Run focused tests and the full CI matrix; inspect the **exact PR head**, review discussions and completed check conclusions before merging. Do not merge failing or unfinished checks.
6. Update the relevant **README, docs index, architecture, operations/Actions guide, user instructions, roadmap, AI-agent guidance, changelog and dated project-state record** when behaviour or workflow inventory changes. Keep historical dates intact, but mark superseded claims plainly. Run link/navigation/documentation consistency tests.
7. Use a Markdown PR description covering scope, test evidence, risk/privacy, feature-flag or approval defaults, incomplete acceptance and recovery. Never paste private HF paths, book titles, token values, contents or raw private API errors into public PRs or Actions logs.

See [release procedure](docs/RELEASING.md) for code-only releases. Do not bump `VERSION`, publish a release, trigger a production HF operation or deploy the separate Reader merely because a documentation PR merged.

After material changes, follow the standing coordination responsibility in [AGENTS.md](AGENTS.md#standing-coordination-responsibility); do not copy private coordination records into public PRs.

## Safety and project boundaries

| Domain | Owner |
| --- | --- |
| Novel downloads and future FreeWebNovel extraction fixes | [Novel-Retriever](https://github.com/RichardDaffern/Novel-Retriever) |
| Private ZIP/EPUB storage, metadata, covers, inspection, verified backup, title maintenance | This Controller |
| Hugging Face OAuth, reading experience, personal shelf state and Cloudflare deployment | [Taiyous-Novel-Library](https://github.com/AdityaSreevatsaK/Taiyous-Novel-Library) |

The `08_restore_novel.cmd` and `09_delete_novel.cmd` tools are placeholders, and there is no automatic whole-library restore. The guarded local `11_clear_hf_data.cmd` content reset is **not** repository deletion. Live synthetic acceptance, backups and maintenance Actions must always be distinguished from confirmed production application.

**Security concerns:** do not include secrets or sensitive dataset contents in public issues. Report potential exposure privately to the repository maintainer and avoid publishing proof-of-concept material that could expose personal data.
