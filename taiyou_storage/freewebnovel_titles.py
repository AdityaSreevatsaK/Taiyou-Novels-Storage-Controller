"""Guarded title-only correction of already stored FreeWebNovel novels.

Preview is read-only. Apply requires a separate private verified pre-change
backup for each novel, a pinned source revision and exact source identity.
No URLs, titles, IDs, chapter contents or private paths reach public logs.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import ZipFile, BadZipFile

from .core import DEFAULT_REPO, validate_catalogue
from .inspection_manifest import manifest_path, upload_sidecar
from .upload import MAX_EPUB, MAX_JSON, MAX_ZIP, UploadError, validate_zip_budget

BACKUP_REPO = "AdityaSreevatsaK/Taiyous-Novels-Backup"
SUFFIX = " | Free Web Novel"
SUFFIX_RE = re.compile(r" \| Free Web Novel\s*$")
CHAPTER_FILE = re.compile(r"chapter_[A-Za-z0-9_-]+\.txt")
NCX = "{http://www.daisy.org/z3986/2005/ncx/}"
XHTML = "{http://www.w3.org/1999/xhtml}"
MAX_CHAPTERS = 30000
ET.register_namespace("", "http://www.w3.org/1999/xhtml")


class TitleRepairError(ValueError):
    """Unsafe or ambiguous source book, never silently repaired."""


def clean_title(text: str) -> str:
    """Remove this exact terminal site suffix only, not arbitrary prose."""
    if not isinstance(text, str):
        raise TitleRepairError("Invalid chapter title")
    match = SUFFIX_RE.search(text)
    if not match:
        return text
    title = text[:match.start()].rstrip()
    if not title:
        raise TitleRepairError("Chapter title becomes empty")
    return title


def is_freewebnovel(url: object) -> bool:
    if not isinstance(url, str):
        return False
    try:
        parts = urlsplit(url)
        return (parts.scheme == "https"
                and (parts.hostname or "").casefold().removeprefix("www.")
                    == "freewebnovel.com"
                and parts.path.startswith("/novel/")
                and not parts.username and not parts.password
                and parts.port in (None, 443))
    except ValueError:
        return False


def _one(z: ZipFile, basename: str):
    entries = [item for item in z.infolist() if not item.is_dir()
               and PurePosixPath(item.filename).name.casefold() == basename]
    if len(entries) != 1:
        raise TitleRepairError("Expected a unique source ZIP member")
    return entries[0]


def _xml(data: bytes) -> ET.Element:
    if len(data) > 12 * 1024 * 1024:
        raise TitleRepairError("Oversized title/TOC XML")
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise TitleRepairError("Invalid XML chapter navigation") from exc


def _xml_bytes(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _archive_components(archive: bytes, epub: bytes, source_url: str):
    if len(archive) > MAX_ZIP or len(epub) > MAX_EPUB:
        raise TitleRepairError("Original book exceeds the Controller safety budget")
    with ZipFile(BytesIO(archive)) as z:
        validate_zip_budget(z)
        names = [item.filename.replace("\\", "/").casefold() for item in z.infolist()]
        if len(names) != len(set(names)):
            raise TitleRepairError("Duplicate or case-aliasing original ZIP members")
        if any(((item.external_attr >> 16) & 0o170000) == 0o120000
               for item in z.infolist()):
            raise TitleRepairError("Original ZIP contains an unsafe symbolic link")
        source = _one(z, "source.epub")
        chapter_manifest = _one(z, "chapters.json")
        metadata_file = _one(z, "metadata.json")
        if z.read(source) != epub:
            raise TitleRepairError("Stored ZIP's EPUB differs from stored source.epub")
        if chapter_manifest.file_size > MAX_JSON or metadata_file.file_size > MAX_JSON:
            raise TitleRepairError("Oversized ZIP catalogue metadata")
        meta = json.loads(z.read(metadata_file))
        if not isinstance(meta, dict) or not is_freewebnovel(meta.get("source_url")):
            raise TitleRepairError("ZIP source is not a verified FreeWebNovel identity")
        target_url = urlsplit(source_url)
        inner_url = urlsplit(meta["source_url"])
        if (target_url.hostname or "").casefold().removeprefix("www.") != (
                inner_url.hostname or "").casefold().removeprefix("www.") or (
                target_url.path.rstrip("/") != inner_url.path.rstrip("/")):
            raise TitleRepairError("ZIP source identity differs from private catalogue")
        rows = json.loads(z.read(chapter_manifest))
        if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_CHAPTERS:
            raise TitleRepairError("Invalid chapter inventory")
        positions = set()
        base = PurePosixPath(chapter_manifest.filename).parent
        for row in rows:
            if not isinstance(row, dict):
                raise TitleRepairError("Invalid chapter index record")
            position, name, title = row.get("position"), row.get("file"), row.get("title")
            if (type(position) is not int or position < 1 or position in positions
                    or not isinstance(name, str) or not CHAPTER_FILE.fullmatch(name)
                    or not isinstance(title, str) or not title.strip()):
                raise TitleRepairError("Invalid chapter position, title or filename")
            positions.add(position)
            path = str(base / name)
            if path not in z.namelist() or z.getinfo(path).is_dir():
                raise TitleRepairError("Missing chapter TXT in original source ZIP")
        if any(b <= a for a, b in zip(
                [r["position"] for r in rows], [r["position"] for r in rows][1:])):
            raise TitleRepairError("Chapter index order differs from source")
        return source.filename, chapter_manifest.filename, rows


def _epub_navigation(epub: bytes, chapter_count: int):
    with ZipFile(BytesIO(epub)) as z:
        validate_zip_budget(z, epub=True)
        names = [item.filename.replace("\\", "/").casefold() for item in z.infolist()]
        if len(names) != len(set(names)):
            raise TitleRepairError("Duplicate or case-aliasing EPUB members")
        if any(((item.external_attr >> 16) & 0o170000) == 0o120000
               for item in z.infolist()):
            raise TitleRepairError("Original EPUB contains an unsafe symbolic link")
        if z.read("mimetype") != b"application/epub+zip":
            raise TitleRepairError("Unrecognised EPUB type")
        container = _xml(z.read("META-INF/container.xml"))
        rootfile = next((n for n in container.iter()
                         if n.tag.rsplit("}", 1)[-1] == "rootfile"), None)
        if rootfile is None or rootfile.get("full-path") != "OEBPS/content.opf":
            raise TitleRepairError("Unsupported EPUB producer layout")
        package = _xml(z.read("OEBPS/content.opf"))
        manifest = {x.get("id"): x.get("href")
                    for x in package.iter()
                    if x.tag.rsplit("}", 1)[-1] == "item"}
        spine = next((x for x in package.iter()
                      if x.tag.rsplit("}", 1)[-1] == "spine"), None)
        if spine is None or manifest.get(spine.get("toc")) != "toc.ncx":
            raise TitleRepairError("Missing declared EPUB TOC")
        spine_refs = [x.get("idref") for x in spine
                      if x.tag.rsplit("}", 1)[-1] == "itemref"
                      and x.get("linear") != "no"]
        if len(spine_refs) != chapter_count:
            raise TitleRepairError("EPUB spine count differs from chapter manifest")
        for index, ref in enumerate(spine_refs, 1):
            if manifest.get(ref) != f"chap{index:06d}.xhtml":
                raise TitleRepairError("Unrecognised EPUB chapter order")
        ncx = _xml(z.read("OEBPS/toc.ncx"))
        nav = ncx.findall(f".//{NCX}navMap/{NCX}navPoint")
        if len(nav) != chapter_count:
            raise TitleRepairError("EPUB TOC count differs from chapters")
        labels = []
        for index, node in enumerate(nav, 1):
            label = node.find(f"{NCX}navLabel/{NCX}text")
            content = node.find(f"{NCX}content")
            if (label is None or label.text is None or content is None
                    or content.get("src") != f"chap{index:06d}.xhtml"):
                raise TitleRepairError("Unrecognised EPUB TOC entry")
            labels.append(label.text)
        return labels


def _rewrite_zip(members: dict[str, bytes], original: bytes) -> bytes:
    stream = BytesIO()
    with ZipFile(BytesIO(original)) as before, ZipFile(stream, "w") as target:
        for item in before.infolist():
            if item.is_dir():
                target.writestr(item, b"")
            else:
                target.writestr(item, members.get(item.filename, before.read(item)))
    return stream.getvalue()


def _rewrite_epub(epub: bytes, original_titles: list[str],
                  corrected_titles: list[str]) -> bytes:
    changes: dict[str, bytes] = {}
    with ZipFile(BytesIO(epub)) as z:
        ncx = _xml(z.read("OEBPS/toc.ncx"))
        nav = ncx.findall(f".//{NCX}navMap/{NCX}navPoint")
        if len(nav) != len(original_titles):
            raise TitleRepairError("Navigation changed during audit")
        for i, (old, new) in enumerate(zip(original_titles, corrected_titles), 1):
            label = nav[i - 1].find(f"{NCX}navLabel/{NCX}text")
            if label is None or label.text != old:
                raise TitleRepairError("TOC chapter title differs from chapter index")
            path = f"OEBPS/chap{i:06d}.xhtml"
            root = _xml(z.read(path))
            head_title = root.find(f"{XHTML}head/{XHTML}title")
            headings = [el for el in root.findall(f".//{XHTML}h3")
                        if "fff_chapter_title" in el.get("class", "").split()]
            if (head_title is None or head_title.text != old
                    or len(headings) != 1 or headings[0].text != old
                    or len(headings[0]) or len(head_title)):
                raise TitleRepairError("Chapter heading does not match EPUB TOC")
            if old != new:
                label.text = new
                head_title.text = new
                headings[0].text = new
                changes[path] = _xml_bytes(root)
        if any(a != b for a, b in zip(original_titles, corrected_titles)):
            changes["OEBPS/toc.ncx"] = _xml_bytes(ncx)
    return _rewrite_zip(changes, epub) if changes else epub


def opening_titles(archive: bytes, epub: bytes, source_url: str) -> tuple[bool, int]:
    """Read titles only, first three chapter slots. Never inspect prose."""
    _, _, rows = _archive_components(archive, epub, source_url)
    toc = _epub_navigation(epub, len(rows))
    upto = min(3, len(rows))
    titles = [rows[i]["title"] for i in range(upto)] + toc[:upto]
    # The first-three gate also sees a suffix present only in the chapter's
    # on-page heading or original TXT, rather than silently skipping it.
    with ZipFile(BytesIO(archive)) as z, ZipFile(BytesIO(epub)) as book:
        manifest = _one(z, "chapters.json")
        base = PurePosixPath(manifest.filename).parent
        for i in range(upto):
            raw = z.read(str(base / rows[i]["file"]))
            header, newline, _ = raw.partition(b"\n")
            if not newline:
                raise TitleRepairError("Original TXT has no chapter title line")
            try:
                titles.append(header.rstrip(b"\r").decode("utf-8"))
            except UnicodeError as exc:
                raise TitleRepairError("Invalid chapter title encoding") from exc
            root = _xml(book.read(f"OEBPS/chap{i+1:06d}.xhtml"))
            head = root.find(f"{XHTML}head/{XHTML}title")
            headings = [node for node in root.findall(f".//{XHTML}h3")
                        if "fff_chapter_title" in node.get("class", "").split()]
            if head is None or len(headings) != 1:
                raise TitleRepairError("Missing required source chapter heading")
            titles.extend((head.text or "", headings[0].text or ""))
    trigger = any(clean_title(title) != title for title in titles)
    return trigger, len(rows)


def repair_novel(archive: bytes, epub: bytes, source_url: str) -> tuple[bytes, bytes, int]:
    """Audit every chapter and change only exact title-only representations.

    Never replace words in chapter prose or change an EPUB spine/href. Reject
    unknown producer structures or inconsistent source manifests.
    """
    source_member, manifest_member, rows = _archive_components(archive, epub, source_url)
    original_titles = [r["title"] for r in rows]
    navigation = _epub_navigation(epub, len(rows))
    if navigation != original_titles:
        raise TitleRepairError("EPUB TOC and original chapter index disagree")
    titles = [clean_title(value) for value in original_titles]
    changed = sum(old != new for old, new in zip(original_titles, titles))
    # Validate EVERY original title representation before declaring a book
    # unchanged. A chapter heading/TXT can be tainted even when TOC is clean.
    next_epub = _rewrite_epub(epub, original_titles, titles)
    modified = {source_member: next_epub}
    with ZipFile(BytesIO(archive)) as z:
        base = PurePosixPath(manifest_member).parent
        updated_rows = deepcopy(rows)
        for old, row, new_title in zip(rows, updated_rows, titles):
            key = str(base / old["file"])
            raw = z.read(key)
            head, sep, tail = raw.partition(b"\n")
            if not sep:
                raise TitleRepairError("Chapter TXT has no title separator")
            has_cr = head.endswith(b"\r")
            try:
                txt_title = head[:-1].decode("utf-8") if has_cr else head.decode("utf-8")
            except UnicodeError as exc:
                raise TitleRepairError("Invalid TXT title encoding") from exc
            if txt_title != old["title"]:
                raise TitleRepairError("TXT chapter title differs from original index")
            digest = sha256(raw).hexdigest()
            if old.get("sha256") and old["sha256"] != digest:
                raise TitleRepairError("Original chapter checksum is inconsistent")
            if new_title != old["title"]:
                modified[key] = (new_title.encode("utf-8")
                                 + (b"\r" if has_cr else b"") + sep + tail)
                row["title"] = new_title
                row["sha256"] = sha256(modified[key]).hexdigest()
        if not changed:
            return archive, epub, 0
        modified[manifest_member] = (json.dumps(updated_rows, ensure_ascii=False,
                                                indent=2) + "\n").encode("utf-8")
    next_archive = _rewrite_zip(modified, archive)
    _, _, final_rows = _archive_components(next_archive, next_epub, source_url)
    if ([r["title"] for r in final_rows] != titles
            or _epub_navigation(next_epub, len(titles)) != titles):
        raise TitleRepairError("Repaired chapter titles failed independent check")
    with ZipFile(BytesIO(next_archive)) as z:
        if z.testzip() is not None:
            raise TitleRepairError("Repaired original ZIP has invalid CRC")
    with ZipFile(BytesIO(next_epub)) as z:
        if z.testzip() is not None:
            raise TitleRepairError("Repaired EPUB has invalid CRC")
    return next_archive, next_epub, changed


def _sha(value: bytes) -> str:
    return sha256(value).hexdigest()


def _fetch(api, repo: str, sha: str, token: str, path: str) -> bytes:
    from huggingface_hub import hf_hub_download
    return Path(hf_hub_download(repo_id=repo, repo_type="dataset",
                                filename=path, revision=sha,
                                token=token)).read_bytes()


def _check_dataset(api, repo: str, token: str) -> str:
    info = api.dataset_info(repo, token=token)
    if info.private is not True or not isinstance(info.sha, str) or not info.sha:
        raise TitleRepairError("Required revision-pinned private HF dataset unavailable")
    return info.sha


def _backup_before_write(api, backup_repo: str, token: str, revision: str,
                         book: dict, sources: dict[str, bytes]) -> None:
    """Independently check copies of every soon-to-be-replaced private object."""
    from huggingface_hub import CommitOperationAdd
    if backup_repo != BACKUP_REPO or not sources:
        raise TitleRepairError("Expected separate private backup destination")
    dest_sha = _check_dataset(api, backup_repo, token)
    prefix = f"maintenance/freewebnovel-chapter-titles/{revision}/{book['id']}/"
    receipt = {
        "version": 1, "source_revision": revision,
        "source_repository": DEFAULT_REPO,
        "files": {path: _sha(data) for path, data in sources.items()},
    }
    required = {prefix + str(i) + ".bin": (name, payload)
                for i, (name, payload) in enumerate(sorted(sources.items()))}
    manifest = prefix + "receipt.json"
    receipt_bytes = (json.dumps(receipt, ensure_ascii=False, sort_keys=True)
                     + "\n").encode()
    names = set(api.list_repo_files(repo_id=backup_repo, repo_type="dataset",
                                    revision=dest_sha, token=token))
    existing = {p for p in names if p.startswith(prefix)}
    if existing and existing != set(required) | {manifest}:
        raise TitleRepairError("Incomplete or conflicting private pre-change backup")
    if not existing:
        with TemporaryDirectory(prefix="taiyou-title-backup-") as folder:
            ops = []
            for index, (destination, (_, payload)) in enumerate(sorted(required.items())):
                local = Path(folder) / f"{index}.bin"
                local.write_bytes(payload)
                ops.append(CommitOperationAdd(path_in_repo=destination,
                                              path_or_fileobj=str(local)))
            local_receipt = Path(folder) / "receipt.json"
            local_receipt.write_bytes(receipt_bytes)
            ops.append(CommitOperationAdd(path_in_repo=manifest,
                                          path_or_fileobj=str(local_receipt)))
            response = api.create_commit(
                repo_id=backup_repo, repo_type="dataset", token=token,
                operations=ops, parent_commit=dest_sha,
                commit_message="Privately preserve novel before verified chapter title repair")
            dest_sha = getattr(response, "oid", None)
            if not isinstance(dest_sha, str) or not dest_sha:
                raise TitleRepairError("Backup commit revision was not confirmed")
    if _fetch(api, backup_repo, dest_sha, token, manifest) != receipt_bytes:
        raise TitleRepairError("Private backup verification receipt mismatch")
    for destination, (_, original) in required.items():
        if _sha(_fetch(api, backup_repo, dest_sha, token, destination)) != _sha(original):
            raise TitleRepairError("Private pre-change backup hash mismatch")


def run(*, api, repo: str, backup_repo: str, token: str,
        apply: bool = False) -> dict[str, int]:
    """Preview first three titles, then full-audit and repair triggered books."""
    from huggingface_hub import CommitOperationAdd
    if repo != DEFAULT_REPO:
        raise TitleRepairError("Only the configured private production dataset is supported")
    if apply and (backup_repo != BACKUP_REPO or backup_repo == repo):
        raise TitleRepairError("A separate expected private backup is mandatory")
    revision = _check_dataset(api, repo, token)
    original_catalogue = _fetch(api, repo, revision, token, "data/library.json")
    catalogue = json.loads(original_catalogue)
    books = validate_catalogue(catalogue)
    candidates = [book for book in books
                  if is_freewebnovel(book["metadata"].get("sourceUrl"))]
    files = set(api.list_repo_files(repo_id=repo, repo_type="dataset",
                                   revision=revision, token=token))
    totals = {"FreeWebNovel novels": len(candidates),
              "Novels screened": 0, "Novels triggered": 0,
              "Chapter titles audited": 0, "Chapter titles to correct": 0,
              "Novels blocked": 0, "Novels repaired": 0,
              "Private backups verified": 0}
    # First pass performs a complete, strict preview for ALL triggered books.
    # Do not write if ANY candidate has inconsistent EPUB/ZIP chapter titles.
    planned = []
    with TemporaryDirectory(prefix="taiyou-freewebnovel-title-") as folder:
        root = Path(folder)
        for index, book in enumerate(candidates):
            try:
                if (book["epubPath"] not in files
                        or book.get("archivePath") not in files):
                    raise TitleRepairError("Original archive or EPUB is absent")
                original_zip = _fetch(api, repo, revision, token, book["archivePath"])
                epub = _fetch(api, repo, revision, token, book["epubPath"])
                triggered, chapter_count = opening_titles(
                    original_zip, epub, book["metadata"]["sourceUrl"])
                totals["Novels screened"] += 1
                if not triggered:
                    continue
                totals["Novels triggered"] += 1
                totals["Chapter titles audited"] += chapter_count
                new_zip, new_epub, count = repair_novel(
                    original_zip, epub, book["metadata"]["sourceUrl"])
                totals["Chapter titles to correct"] += count
                if count:
                    path = root / str(index)
                    path.mkdir()
                    (path / "original.zip").write_bytes(original_zip)
                    (path / "source.epub").write_bytes(epub)
                    (path / "corrected.zip").write_bytes(new_zip)
                    (path / "corrected.epub").write_bytes(new_epub)
                    planned.append((book["id"], path))
            except (TitleRepairError, KeyError, ValueError, OSError,
                    BadZipFile, ET.ParseError, UploadError, TypeError):
                totals["Novels blocked"] += 1
        if totals["Novels blocked"]:
            # There are no writes until the complete preflight succeeds.
            return totals
        if not apply:
            return totals
        _check_dataset(api, backup_repo, token)
        current_rev = revision
        current_catalogue = catalogue
        for ident, path in planned:
            entry = next(book for book in current_catalogue["books"]
                         if book["id"] == ident)
            if _check_dataset(api, repo, token) != current_rev:
                raise TitleRepairError("Dataset advanced during title repair; re-preview")
            previous_zip = (path / "original.zip").read_bytes()
            previous_epub = (path / "source.epub").read_bytes()
            corrected_zip = (path / "corrected.zip").read_bytes()
            corrected_epub = (path / "corrected.epub").read_bytes()
            sidecar = manifest_path(entry)
            prior_sidecar = (_fetch(api, repo, current_rev, token, sidecar)
                             if sidecar in files else None)
            catalogue_bytes = (json.dumps(current_catalogue,
                                           ensure_ascii=False, indent=2) + "\n").encode()
            if totals["Novels repaired"] == 0:
                catalogue_bytes = original_catalogue
            backup_sources = {
                entry["archivePath"]: previous_zip,
                entry["epubPath"]: previous_epub,
                "data/library.json": catalogue_bytes,
            }
            if prior_sidecar is not None:
                backup_sources[sidecar] = prior_sidecar
            _backup_before_write(api, backup_repo, token, current_rev,
                                 entry, backup_sources)
            totals["Private backups verified"] += 1
            # Source can change concurrently during the backup.
            if _check_dataset(api, repo, token) != current_rev:
                raise TitleRepairError("Source changed after backup; no repair commit made")
            next_catalogue = deepcopy(current_catalogue)
            updated = next(book for book in next_catalogue["books"]
                           if book["id"] == ident)
            if "size" in updated["metadata"]:
                updated["metadata"]["size"] = len(corrected_epub)
            revised_catalogue = (json.dumps(next_catalogue,
                                             ensure_ascii=False, indent=2) + "\n").encode()
            sidecar_bytes = upload_sidecar(updated, path / "corrected.zip",
                                           corrected_epub)
            (path / "library.json").write_bytes(revised_catalogue)
            (path / "inspection-manifest.json").write_bytes(sidecar_bytes)
            ops = [
                CommitOperationAdd(path_in_repo=updated["archivePath"],
                                   path_or_fileobj=str(path / "corrected.zip")),
                CommitOperationAdd(path_in_repo=updated["epubPath"],
                                   path_or_fileobj=str(path / "corrected.epub")),
                CommitOperationAdd(path_in_repo="data/library.json",
                                   path_or_fileobj=str(path / "library.json")),
                CommitOperationAdd(path_in_repo=sidecar,
                                   path_or_fileobj=str(path / "inspection-manifest.json")),
            ]
            response = api.create_commit(repo_id=repo, repo_type="dataset",
                                         token=token, operations=ops,
                                         parent_commit=current_rev,
                                         commit_message="Correct verified FreeWebNovel chapter-title suffix")
            after_rev = getattr(response, "oid", None)
            if not isinstance(after_rev, str) or not after_rev:
                raise TitleRepairError("Source repair commit revision could not be verified")
            current_catalogue = next_catalogue
            current_rev = after_rev
            files.add(sidecar)
            totals["Novels repaired"] += 1
        return totals


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true",
                        help="Write only after independent private backups")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--backup-repo", default=BACKUP_REPO)
    args = parser.parse_args(argv)
    token = os.environ.get("HF_TOKEN", "")
    if not token:
        print("ERROR: A scoped private Hugging Face credential is required.",
              file=sys.stderr)
        return 2
    from huggingface_hub import HfApi
    try:
        result = run(api=HfApi(), repo=args.repo, backup_repo=args.backup_repo,
                     token=token, apply=args.apply)
        for key, value in result.items():
            print(f"{key}: {value}")
        if result["Novels blocked"]:
            print("ERROR: Some books have inconsistent formats. No unaudited titles were changed.",
                  file=sys.stderr)
            return 2
        return 0
    except Exception:
        # Raw exceptions can contain private paths/IDs; never publish them.
        print("ERROR: Verified FreeWebNovel chapter-title repair stopped. "
              "Completed atomic books remain; rerun preview before retry.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
