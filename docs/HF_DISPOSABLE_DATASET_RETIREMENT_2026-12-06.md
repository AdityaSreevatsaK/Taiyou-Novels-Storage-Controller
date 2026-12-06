# Private Hugging Face acceptance dataset retirement, 6 December 2026

This one-off cleanup applies **only** to the author's old, private synthetic
acceptance datasets. It does not clear the contents of any production dataset.

## Source evidence

The [Controller](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller)
contains the test-harness code that generated exactly these names, with run IDs
confirmed against GitHub Actions' immutable historical runs:

| Test | Historical GitHub run | Expected datasets |
| --- | --- | ---: |
| Remote backup resumed after token update | [45124863333](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45124863333), attempt 2 | 2 |
| Remote backup error-origin diagnostic | [45240902309](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45240902309) | 2 |
| Xet compatibility diagnostic | [45435388468](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45435388468) | 2 |
| Full-verified backup synthetic acceptance | [45436984800](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45436984800) | 2 |
| Novel cloud-import synthetic acceptance | [45836547414](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/45836547414) | 1 |
| Readable folder historical acceptance | [43431262417](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/43431262417) | 1 |

The first **nine** repositories were created by the test-only harnesses,
with unique GitHub run and attempt suffixes. Their workflows were retired
in PR #73. The tenth was manually pre-created for the completed 13 November
readable-folder migration test, and its workflow is also retired.

## Protected datasets

- `AdityaSreevatsaK/Taiyous-Novels`: **keep**, production novels.
- `AdityaSreevatsaK/Taiyous-Manga`: **keep**, production manga.
- `AdityaSreevatsaK/Taiyous-Novels-Backup`: **keep**, private
  backups and original-source preservation. Do not delete merely because
  it has a low recent download count.
- `AdityaSreevatsaK/AlphaAgent-Data`: **keep**, unrelated external
  application dataset, with a viewer rather than owner relationship
  shown in the supplied account screenshot.

## Verification before any deletion

The retired, temporary cleanup code and GitHub Action:

1. List **only ten exact fixed IDs**, not arbitrary prefixes, repository
   names, HF search results or command-line supplied targets.
2. Verify the correct authenticated HF owner, exact private namespace,
   dataset type, immutable revision and expected creation-date windows.
3. For synthetic backup sources, require the exact fixture inventory,
   `synthetic_only` marker and the single fixed dummy book ID.
4. For synthetic destinations, accept only synthetic snapshot and receipt
   locations, never unrelated personal-state files.
5. For synthetic imports, require the three precisely named dummy books
   and known fictional source identifiers.
6. For readable migration, require an empty/baseline-only repository.
   Any later unrelated contents block deletion.
7. In a **separate** change, allow deletion only for verified candidates,
   rechecking private metadata and revision immediately before each
   exact `HfApi.delete_repo(repo_type="dataset")` call.
8. Record public **numeric counts only**, never private dataset paths or
   raw HF error messages. Skip inaccessible, unexpected or changed repos.

No changes to public GitHub source files, production HF datasets, backups,
novel text or user account access controls are required. After the live cleanup, the temporary Action and deletion helper were
retired; this historical record and the Actions evidence are retained.

**Important:** passing GitHub CI does not establish any Hugging Face
deletion. Only the live, independently checked cleanup Action's result
can support a claim that repositories were actually removed.

## Verified live cleanup: 7 December 2026

- [Read-only inventory run #47686176676](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47686176676): **passed**; 10 candidate datasets, 5 fully verified, 4 blocked, 1 inaccessible, and 0 deleted.
- [Restricted apply run #47686493163](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47686493163): **passed**; reverified the same 5 synthetic candidates and deleted **exactly 5**, with **0 deletion errors and 0 protected deletions**.
- Deleted classes: **4 disposable backup source datasets** and **1 disposable cloud-import dataset**. No existing production book, artwork or personal record was targeted.
- **4 backup destination datasets** were accessible but failed strict synthetic-file verification. They have **not** been deleted or proven to contain only disposable data.
- **1 readable-folder test dataset** was inaccessible or absent with the available credentials. It has **not** been deleted.
- The production Novels, Manga and Novels-Backup datasets and unrelated AlphaAgent-Data are explicitly protected and untouched by the cleanup.
- This follow-up PR retires the temporary GitHub Action, deletion script and their tests, preventing accidental replay. Evidence is kept in this document and historical GitHub Actions runs.

**Remaining work:** inspect the four blocked destination inventories privately and resolve the readable-folder dataset's access/existence, if further removal is desired. No deletion should be attempted by prefix matching, without confirming all contained data is synthetic. The permanent production backup workflows remain in place.

## Follow-up: four private backup destinations, 7 December 2026

The read-only post-cleanup [inventory run #47695207567](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695207567)
**passed**, inspecting exactly the four historical destinations.
All four were private with matching owner identity, creation-date windows
and immutable snapshot SHA structure. The earlier deletion predicate
incorrectly disallowed the original repository's auto-generated
`.gitattributes` object copied under `snapshots/<sha>/files/`.

- Three partial-copy destinations contained exactly three snapshot files
  each: two synthetic fixtures and copied `.gitattributes`.
- The completed full-verified destination contained exactly seven snapshot
  files: five synthetic fixtures, copied `.gitattributes`, and its
  independently verified-backup manifest.
- All four had **zero unexpected filenames or extra directories** at
  the revision used for the inventory. This alone is not byte-level proof.
- A separate follow-up change adds byte-for-byte verification of every
  synthetic file against the original deterministic fixture generator,
  compares copied `.gitattributes` to its own HF-generated root baseline,
  and checks the full-backup manifest's source-repo, source-revision,
  file sizes and SHA-256 entries. Delete is permitted **only if every
  check passes at a fresh pinned revision**. There is no generic name-based
  deletion and no use of public/private production novel files.

**Do not record the destinations as deleted until a successful live
post-merge Actions run confirms their exact disappearance.** The older
`Taiyou-Readable-Folder-Test` remains out of scope and must not be
removed as a side effect.

## Final full-verified destination compatibility check, 7 December 2026

- [Byte-verified deletion run #47695849705](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695849705)
  passed: **3 additional** historical partial-copy destinations deleted,
  with 3 confirmed disappearances, zero deletion errors and no protected
  deletion. Cumulative confirmed deletions: **8 synthetic datasets**.
- Read-only [destination probe #47695207567, attempt 2](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695207567)
  confirmed the **remaining** repository is the one completed,
  full-verified snapshot from run #45436984800. It is private with exactly
  six copied snapshot files plus its manifest. No unrecognised file names.
- Its ZIP/EPUB fixtures were created at a specific historical time;
  Python `ZipFile.writestr` embeds entry timestamps, so regenerating the
  same fully synthetic book today need not yield identical archive bytes.
  The new stricter follow-up verifier allows differences in ZIP entry dates
  **only**. All ZIP member names, compression, attributes and every file
  payload must still match the deterministic test fixture; the ZIP must
  embed exactly the separately saved EPUB bytes, and every manifest hash,
  size, source identity and pinned SHA must remain valid.
- The remaining repository is not authorised for deletion merely because
  its name looks like a test. Only a completed live post-merge check that
  independently proves these invariants and confirms deletion can establish
  final cleanup. The older readable-folder test dataset remains out of scope.

## Completion: 7 December 2026

- [Verified partial-destination deletion #47695849705](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47695849705)
  confirmed **3 more synthetic datasets deleted and gone**, zero deletion
  errors and zero protected deletions.
- [Final full-destination deletion #47696569234](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47696569234)
  confirmed **1 additional synthetic dataset deleted and gone** after
  comparing all EPUB and ZIP entry names, ordering, compression, attributes,
  all chapter/body payload bytes and the completed private backup manifest.
  ZIP packaging timestamps were the only permitted differences.
- Combined with [first cleanup #47686493163](https://github.com/AdityaSreevatsaK/Taiyou-Novels-Storage-Controller/actions/runs/47686493163)
  (5 verified deletions), **9 synthetic datasets were deleted**:
  4 backup sources, 4 backup destinations and 1 cloud-import acceptance.
  All deletion errors and protected deletion counts were **zero**.
- The temporary destination inventory Action, exact-target delete helper
  and standalone tests have been removed after successful verification;
  this dated ledger and historical GitHub run results are retained.
- Protected production datasets `Taiyous-Novels`,
  `Taiyous-Novels-Backup`, `Taiyous-Manga` and unrelated
  `AlphaAgent-Data` were not deletion targets.
- **Outstanding:** `Taiyou-Readable-Folder-Test` was previously
  inaccessible/absent to the available credentials; it was never
  removed by these workflows. Its continued existence and contents
  should be separately verified before any additional deletion.

This final confirmed outcome supersedes intermediate *proposed*,
*blocked* and *pending* statements in the chronological sections above.
