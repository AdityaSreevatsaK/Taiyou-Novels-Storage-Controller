# FreeWebNovel chapter-title suffix maintenance

## What the GitHub Action does

Open [**HF - Audit and fix FreeWebNovel chapter title suffixes**](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/workflows/hf-fix-freewebnovel-titles.yml)
in the **Storage Controller** repository, select `master`, then click
**Run workflow**.

1. Leave `apply_changes=false` for the **read-only preview**.
2. The Controller selects only private-catalogue books whose canonical
   `metadata.sourceUrl` is `https://freewebnovel.com/novel/...`.
3. For every selected book, it reads the first **three** chapter titles
   from both the original ZIP's `chapters.json` and the EPUB navigation
   table of contents. If **any** of those titles ends with the exact
   suffix ` | Free Web Novel`, it audits **every chapter of that book**.
4. Within a triggered book it removes the suffix, wherever present, from
   `chapters.json`, the **first title line** in each matching chapter
   TXT, the EPUB NCX navigation label, and the matching EPUB XHTML
   `<title>` and chapter `<h3>` heading. It updates per-chapter
   SHA-256 values and recalculates the inspection manifest.
5. Run again with `apply_changes=true` **only after reviewing the
   preview counts**. Each affected book is saved to a **separate private
   backup dataset**, independently read back and SHA-256 verified,
   before the revision-guarded production write.

**No suffix detected in the first three chapters:** the book is skipped
without auditing later chapters. That is the requested trigger rule, not
a claim that all titles in that book are clean.

**Exact-match only:** an unrelated title, a suffix appearing in the
middle of a title, and the same phrase within chapter prose are never
replaced. The action does not fetch chapter pages from FreeWebNovel,
redownload any novel, change novel IDs or file references, or modify
reader progress, personal tags, notes, ratings, cover files or collections.
It preserves the ZIP/EPUB structure, spine order and all non-title
chapter prose. Existing `metadata.size` is recalculated if present.

## Safety and prerequisites

- This is a **manual** workflow on trusted Controller `master`.
  GitHub permissions are `contents: read`; no novel ZIP, EPUB, title
  or audit report is uploaded to public GitHub.
- The initial preview needs `HF_INSPECTION_READ_TOKEN` (falling back to
  `HF_STORAGE_CONTROLLER_TOKEN`). Apply needs
  `HF_STORAGE_CONTROLLER_TOKEN` with read/write access to the production
  private source and **separate existing private**
  `AdityaSreevatsaK/Taiyous-Novels-Backup` dataset.
- The private backup is **created before each actual repair**, stored
  under `maintenance/freewebnovel-chapter-titles/<pinned-source-sha>/<novel-id>/`
  in the backup dataset, with original ZIP, EPUB, catalogue, existing
  inspection sidecar (if present) and an independently verified receipt.
  These are private original files for later human-reviewed recovery,
  **not** a new automatic restore feature or replacement for a whole-library
  snapshot.
- Any unrecognised producer format, conflicting chapter/TOC labels,
  missing original EPUB, mismatching archive bytes, broken checksum
  or unsupported layout blocks apply **before any production write**.
  No arbitrary text rewriting is allowed.
- Each successful book repair is one atomic Hugging Face commit using
  `parent_commit`. If another writer advances the source revision,
  the operation stops. Earlier successful books are retained and a
  subsequent preview/replay skips titles already clean.
- GitHub Actions shows **only numeric counts**:
  `FreeWebNovel novels`, `Novels screened`, `Novels triggered`,
  `Chapter titles audited`, `Chapter titles to correct`,
  `Novels blocked`, `Novels repaired`, and
  `Private backups verified`.
  No private book titles, IDs, paths or chapter text are logged.
- This workflow does not automatically trigger on push and does not
  make production writes during ordinary repository CI.

## Recovery and limitations

The private pre-change backup contains exact source bytes, with hashes
and the pinned revision. Restoration, if ever necessary, is a separate
manual, identity-checked operation. Do **not** delete or reset the
production dataset to test this feature.

This tool handles the **current FreeWebNovel Retriever layout**:
`source.epub`, `chapters.json` and `chapter_*.txt` inside the
original ZIP; EPUB2 NCX/OPF and `fff_chapter_title` XHTML headings.
Other EPUB layouts fail closed rather than risking chapter corruption.

The feature is independently tested in offline CI using only synthetic
novels and a simulated private HF dataset. Passing code CI does not
mean an existing production novel has already been scanned or repaired.

## Production evidence, 20 December 2026

On 20 December 2026, production preview [#50591490519](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50591490519) screened all 36 eligible FreeWebNovel novels and fully audited 28,393 chapter titles, identifying 28,347 corrections and zero blocked novels. Authorised apply [#50591698286](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50591698286) completed 36 repairs with 36 independently hash-verified private per-book backups, zero blocked novels and successful CI job conclusion. The read-only post-repair preview [#50593794946](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/50593794946) screened 36 novels, triggered zero and reported zero corrections/blocked novels. It audited zero full chapter sets because no opening-three-title trigger remained; this is not an independent exhaustive post-write audit or authenticated Reader acceptance. Counts are dated, not a live catalogue inventory.

Apply took approximately 22 minutes. `github_output.py` captures child output until completion; the script prepares all candidates before writes, then verifies and commits each book sequentially. An in-progress step without output is not evidence of a stall. If apply fails, previously committed books remain; run preview against the new source revision before retrying. Future improvements (not implemented): privacy-safe progress counts and an optional exhaustive read-only audit.
