"""Synthetic-only tests for FreeWebNovel chapter-title correction and backups."""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo, ZIP_STORED

from taiyou_storage.core import DEFAULT_REPO
from taiyou_storage.freewebnovel_titles import (
    BACKUP_REPO, TitleRepairError, clean_title, is_freewebnovel,
    opening_titles, repair_novel, run,
)

URL = "https://freewebnovel.com/novel/synthetic-archived-story"
ID = "a" * 24
BODY = "The chapter body includes | Free Web Novel, which is story text and must stay."
SUFFIX = " | Free Web Novel"


def make_epub(titles: list[str]) -> bytes:
    from xml.sax.saxutils import escape
    opf = ('<?xml version="1.0" encoding="utf-8"?>'
           '<package xmlns="http://www.idpf.org/2007/opf" version="2.0">'
           '<metadata><title>Fictional Story</title></metadata>'
           '<manifest><item id="toc" href="toc.ncx" '
           'media-type="application/x-dtbncx+xml"/>'
           + "".join(f'<item id="chap{i}" href="chap{i:06d}.xhtml" '
                     'media-type="application/xhtml+xml"/>'
                     for i in range(1, len(titles) + 1))
           + '</manifest><spine toc="toc">'
           + "".join(f'<itemref idref="chap{i}"/>'
                     for i in range(1, len(titles) + 1))
           + '</spine></package>')
    ncx = ('<?xml version="1.0" encoding="utf-8"?>'
           '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
           '<navMap>' + "".join(
               f'<navPoint id="nav{i}"><navLabel><text>{escape(title)}</text></navLabel>'
               f'<content src="chap{i:06d}.xhtml"/></navPoint>'
               for i, title in enumerate(titles, 1)
           ) + '</navMap></ncx>')
    content = BytesIO()
    with ZipFile(content, "w") as zipf:
        zipf.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        zipf.writestr("META-INF/container.xml",
                      '<container><rootfile full-path="OEBPS/content.opf"/></container>')
        zipf.writestr("OEBPS/content.opf", opf)
        zipf.writestr("OEBPS/toc.ncx", ncx)
        for i, title in enumerate(titles, 1):
            zipf.writestr(
                f"OEBPS/chap{i:06d}.xhtml",
                '<?xml version="1.0" encoding="utf-8"?>'
                '<html xmlns="http://www.w3.org/1999/xhtml"><head>'
                f'<title>{escape(title)}</title></head>'
                '<body class="fff_chapter">'
                f'<h3 class="fff_chapter_title">{escape(title)}</h3>'
                f'<p>{escape(BODY)}</p></body></html>')
    return content.getvalue()


def make_archive(titles: list[str], source: str = URL):
    epub = make_epub(titles)
    rows = []
    archive = BytesIO()
    with ZipFile(archive, "w") as z:
        z.writestr("book/source.epub", epub)
        z.writestr("book/metadata.json", json.dumps({
            "title": "Fictional Story", "author": "Test Author",
            "source_url": source, "chapter_count": len(titles),
        }))
        for i, title in enumerate(titles, 1):
            filename = f"chapter_{i:05d}.txt"
            contents = f"{title}\n\n{BODY}\n".encode()
            z.writestr("book/" + filename, contents)
            rows.append({"position": i, "chapter_number": i,
                         "title": title, "file": filename,
                         "sha256": sha256(contents).hexdigest()})
        z.writestr("book/chapters.json", json.dumps(rows))
        z.writestr("book/cover.png", b"unrelated existing cover fixture")
    return archive.getvalue(), epub


def make_record(ident=ID, url=URL, title="Fictional Story"):
    directory = f"data/novels/{ident}"
    return {"id": ident, "epubPath": directory + "/source.epub",
            "archivePath": directory + "/original.zip",
            "metadata": {
                "id": ident, "title": title, "author": "Test Author",
                "sourceUrl": url, "chapterCount": 5, "size": 150,
                "personalTags": ["Original"], "progress": 77,
                "personalReview": "Keep this private",
                "rating": 9, "status": "Ongoing", "coverPath": directory + "/cover.png",
            }}


def inspect_text(zipdata: bytes):
    with ZipFile(BytesIO(zipdata)) as z:
        rows = json.loads(z.read("book/chapters.json"))
        files = [z.read("book/" + r["file"]) for r in rows]
        for row, data in zip(rows, files):
            assert sha256(data).hexdigest() == row["sha256"]
        return rows, files, z.read("book/cover.png")


class FakePrivateHub:
    def __init__(self, initial):
        self.data = {
            DEFAULT_REPO: {("1" * 40): deepcopy(initial)},
            BACKUP_REPO: {("2" * 40): {".gitattributes": b"private test"}},
        }
        self.head = {DEFAULT_REPO: "1" * 40, BACKUP_REPO: "2" * 40}
        self.commits = []
        self.private = {DEFAULT_REPO: True, BACKUP_REPO: True}
        self.advance_source_on_backup = False

    def dataset_info(self, repo, token=None):
        return SimpleNamespace(private=self.private[repo], sha=self.head[repo])

    def list_repo_files(self, repo_id, repo_type, revision, token=None):
        self._check(repo_id, repo_type, revision)
        return list(self.data[repo_id][revision])

    def _check(self, repo, typ, revision):
        assert typ == "dataset"
        assert revision in self.data[repo]

    def read(self, repo, sha, path):
        return self.data[repo][sha][path]

    def create_commit(self, **kwargs):
        repo = kwargs["repo_id"]
        assert kwargs["repo_type"] == "dataset"
        assert kwargs["parent_commit"] == self.head[repo]
        previous = self.data[repo][self.head[repo]]
        updated = dict(previous)
        for op in kwargs["operations"]:
            updated[op.path_in_repo] = Path(op.path_or_fileobj).read_bytes()
        new_sha = f"{len(self.commits) + 3:040x}"
        self.data[repo][new_sha] = updated
        self.head[repo] = new_sha
        self.commits.append((repo, new_sha, [op.path_in_repo for op in kwargs["operations"]]))
        if repo == BACKUP_REPO and self.advance_source_on_backup:
            original = self.data[DEFAULT_REPO][self.head[DEFAULT_REPO]]
            self.data[DEFAULT_REPO]["f" * 40] = dict(original)
            self.head[DEFAULT_REPO] = "f" * 40
        return SimpleNamespace(oid=new_sha)


class SourceTitleTests(unittest.TestCase):
    def test_exact_terminal_suffix_only(self):
        self.assertEqual(clean_title("Chapter 1" + SUFFIX), "Chapter 1")
        self.assertEqual(clean_title("Chapter 1" + SUFFIX + "  "), "Chapter 1")
        for title in ("Chapter 1 | Free Web Novel page 2", "Chapter 1 | Another Site",
                      "Chapter 1" + SUFFIX.lower(), "Chapter 1"):
            self.assertEqual(clean_title(title), title)
        with self.assertRaises(TitleRepairError):
            clean_title(SUFFIX)

    def test_source_filter_is_exact_and_private_repo_not_inferred(self):
        self.assertTrue(is_freewebnovel(URL))
        self.assertTrue(is_freewebnovel(URL.replace("https://", "https://www.")))
        for url in ("https://maliciousfreewebnovel.com/novel/a",
                    "https://freewebnovel.com.evil.tld/novel/a",
                    "http://freewebnovel.com/novel/a", "https://novelfull.com/book",
                    "https://freewebnovel.com/other", "", None):
            with self.subTest(url=url):
                self.assertFalse(is_freewebnovel(url))

    def test_first_three_trigger_full_novel_and_preserve_prose(self):
        titles = ["Chapter 1" + SUFFIX, "Chapter 2", "Chapter 3",
                  "Chapter 4" + SUFFIX, "Chapter 5" + SUFFIX]
        before, epub = make_archive(titles)
        trigger, total = opening_titles(before, epub, URL)
        self.assertTrue(trigger)
        self.assertEqual(total, 5)
        after, updated_epub, changed = repair_novel(before, epub, URL)
        self.assertEqual(changed, 3)
        self.assertNotEqual(after, before)
        self.assertNotEqual(updated_epub, epub)
        self.assertEqual(opening_titles(after, updated_epub, URL), (False, 5))
        cleaned_rows, cleaned_files, cover = inspect_text(after)
        self.assertEqual([r["title"] for r in cleaned_rows],
                         [f"Chapter {i}" for i in range(1, 6)])
        self.assertTrue(all(BODY.encode() in text for text in cleaned_files))
        self.assertEqual(cover, b"unrelated existing cover fixture")
        with ZipFile(BytesIO(epub)) as old, ZipFile(BytesIO(updated_epub)) as new:
            self.assertEqual(old.read("OEBPS/content.opf"), new.read("OEBPS/content.opf"))
            for i in range(1, 6):
                raw = new.read(f"OEBPS/chap{i:06d}.xhtml")
                self.assertIn(BODY.encode(), raw)
                self.assertNotIn(SUFFIX.encode(), raw.split(b"</h3>")[0])

    def test_only_late_suffix_does_not_trigger(self):
        titles = ["Chapter 1", "Chapter 2", "Chapter 3",
                  "Chapter 4" + SUFFIX]
        original, epub = make_archive(titles)
        self.assertEqual(opening_titles(original, epub, URL), (False, 4))

    def test_detect_opening_suffix_only_in_epub_chapter_heading(self):
        original, epub = make_archive(["Chapter 1", "Chapter 2", "Chapter 3"])
        with ZipFile(BytesIO(epub)) as source:
            members = {m.filename: source.read(m) for m in source.infolist()}
        chapter = "OEBPS/chap000001.xhtml"
        members[chapter] = members[chapter].replace(
            b"Chapter 1</h3>", b"Chapter 1 | Free Web Novel</h3>")
        edited = BytesIO()
        with ZipFile(edited, "w") as target:
            for name, raw in members.items():
                target.writestr(name, raw)
        with ZipFile(BytesIO(original)) as source:
            outer_members = {m.filename: source.read(m) for m in source.infolist()}
        outer_members["book/source.epub"] = edited.getvalue()
        changed = BytesIO()
        with ZipFile(changed, "w") as target:
            for name, raw in outer_members.items():
                target.writestr(name, raw)
        self.assertEqual(opening_titles(changed.getvalue(), edited.getvalue(), URL),
                         (True, 3))
        with self.assertRaisesRegex(TitleRepairError, "heading"):
            repair_novel(changed.getvalue(), edited.getvalue(), URL)

    def test_duplicate_archive_members_fail_closed(self):
        original, epub = make_archive(["Chapter 1" + SUFFIX, "Chapter 2"])
        with ZipFile(BytesIO(original)) as source:
            members = [(m.filename, source.read(m)) for m in source.infolist()]
        corrupt = BytesIO()
        with ZipFile(corrupt, "w") as target:
            for name, raw in members:
                target.writestr(name, raw)
            target.writestr("book/CHAPTERS.JSON", b"[]")
        with self.assertRaisesRegex(TitleRepairError, "Duplicate"):
            opening_titles(corrupt.getvalue(), epub, URL)

    def test_symlink_inside_original_zip_is_rejected(self):
        original, epub = make_archive(["Chapter 1" + SUFFIX, "Chapter 2"])
        with ZipFile(BytesIO(original)) as z:
            payload = {entry.filename: z.read(entry) for entry in z.infolist()}
        broken = BytesIO()
        with ZipFile(broken, "w") as z:
            for name, content in payload.items():
                z.writestr(name, content)
            shortcut = ZipInfo("book/source-symlink")
            shortcut.create_system = 3
            shortcut.external_attr = (0o120777 << 16)
            z.writestr(shortcut, "private")
        with self.assertRaisesRegex(TitleRepairError, "symbolic link"):
            opening_titles(broken.getvalue(), epub, URL)

    def test_mismatched_epub_archive_and_chapter_hash_fail_closed(self):
        a, ep = make_archive(["Chapter 1" + SUFFIX, "Chapter 2"])
        _, wrong_epub = make_archive(["Chapter X" + SUFFIX, "Chapter 2"])
        with self.assertRaisesRegex(TitleRepairError, "differs"):
            opening_titles(a, wrong_epub, URL)
        with self.assertRaisesRegex(TitleRepairError, "identity"):
            opening_titles(a, ep, "https://freewebnovel.com/novel/other")
        with ZipFile(BytesIO(a)) as z:
            payload = {item.filename: z.read(item) for item in z.infolist()}
        data = json.loads(payload["book/chapters.json"])
        data[0]["sha256"] = "0" * 64
        payload["book/chapters.json"] = json.dumps(data).encode()
        tampered = BytesIO()
        with ZipFile(tampered, "w") as z:
            for path, content in payload.items():
                z.writestr(path, content)
        with self.assertRaisesRegex(TitleRepairError, "checksum"):
            repair_novel(tampered.getvalue(), ep, URL)


class CloudRepairTests(unittest.TestCase):
    def _hub(self):
        archive, epub = make_archive([
            "Chapter 1" + SUFFIX, "Chapter 2", "Chapter 3",
            "Chapter 4" + SUFFIX, "Chapter 5"])
        record = make_record()
        catalogue = {"version": 1, "books": [record]}
        files = {
            "data/library.json": (json.dumps(catalogue) + "\n").encode(),
            record["archivePath"]: archive,
            record["epubPath"]: epub,
            f"data/novels/{ID}/inspection-manifest.json": b'{"old":"evidence"}',
            record["metadata"]["coverPath"]: b"existing original cover",
        }
        return FakePrivateHub(files), record, files

    @patch("taiyou_storage.freewebnovel_titles._fetch")
    def test_preview_does_not_write_and_apply_backs_up_before_repair(self, fetch):
        hub, book, originals = self._hub()
        fetch.side_effect = lambda api, repo, sha, token, path: hub.read(repo, sha, path)
        planned = run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                      token="fake", apply=False)
        self.assertEqual(planned["Novels triggered"], 1)
        self.assertEqual(planned["Chapter titles to correct"], 2)
        self.assertEqual(planned["Novels repaired"], 0)
        self.assertEqual(hub.commits, [])
        applied = run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                      token="fake", apply=True)
        self.assertEqual(applied["Novels repaired"], 1)
        self.assertEqual(applied["Private backups verified"], 1)
        self.assertEqual([x[0] for x in hub.commits], [BACKUP_REPO, DEFAULT_REPO])
        saved = hub.data[DEFAULT_REPO][hub.head[DEFAULT_REPO]]
        repaired_rows, _, _ = inspect_text(saved[book["archivePath"]])
        self.assertEqual(repaired_rows[0]["title"], "Chapter 1")
        self.assertEqual(saved[book["metadata"]["coverPath"]],
                         originals[book["metadata"]["coverPath"]])
        catalogue = json.loads(saved["data/library.json"])
        meta = catalogue["books"][0]["metadata"]
        self.assertEqual(meta["progress"], 77)
        self.assertEqual(meta["personalReview"], "Keep this private")
        self.assertEqual(meta["personalTags"], ["Original"])
        self.assertEqual(meta["rating"], 9)
        self.assertEqual(meta["status"], "Ongoing")
        self.assertEqual(meta["size"], len(saved[book["epubPath"]]))
        # Original archive and original catalogue are retained in PRIVATE backups.
        backup = hub.data[BACKUP_REPO][hub.head[BACKUP_REPO]]
        self.assertIn(originals[book["archivePath"]], backup.values())
        self.assertIn(originals["data/library.json"], backup.values())
        replay = run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                     token="fake", apply=True)
        self.assertEqual(replay["Novels repaired"], 0)
        self.assertEqual(len(hub.commits), 2)

    @patch("taiyou_storage.freewebnovel_titles._fetch")
    def test_nonprivate_backup_rejects_without_source_write(self, fetch):
        hub, _, _ = self._hub()
        fetch.side_effect = lambda api, repo, sha, token, path: hub.read(repo, sha, path)
        hub.private[BACKUP_REPO] = False
        with self.assertRaises(TitleRepairError):
            run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                token="fake", apply=True)
        self.assertEqual(hub.commits, [])

    @patch("taiyou_storage.freewebnovel_titles._fetch")
    def test_concurrent_source_update_after_backup_refuses_repair(self, fetch):
        hub, _, _ = self._hub()
        fetch.side_effect = lambda api, repo, sha, token, path: hub.read(repo, sha, path)
        hub.advance_source_on_backup = True
        with self.assertRaisesRegex(TitleRepairError, "changed after backup"):
            run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                token="fake", apply=True)
        self.assertEqual([x[0] for x in hub.commits], [BACKUP_REPO])

    @patch("taiyou_storage.freewebnovel_titles._fetch")
    def test_blocked_candidate_prevents_all_writes(self, fetch):
        hub, book, _ = self._hub()
        fetch.side_effect = lambda api, repo, sha, token, path: hub.read(repo, sha, path)
        sha = hub.head[DEFAULT_REPO]
        hub.data[DEFAULT_REPO][sha][book["epubPath"]] = b"not an epub"
        result = run(api=hub, repo=DEFAULT_REPO, backup_repo=BACKUP_REPO,
                     token="fake", apply=True)
        self.assertEqual(result["Novels blocked"], 1)
        self.assertEqual(hub.commits, [])


if __name__ == "__main__":
    unittest.main()
