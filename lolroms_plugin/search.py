"""Search and import for lolroms.com.

Search uses the site's own search (`https://lolroms.com/?q=...`), which looks
across the whole site and returns file paths, dates and sizes in one small
page. It stops at 500 results, newest first, so a broad title can push older
files for the platform you asked about off the page. When that happens and a
platform was given, the platform's folder listing is read as well and matched
locally, so nothing is missed.

Import hands ROM Hub the file's address on lolroms.com; ROM Hub downloads it,
checks it and files it. This plugin never downloads anything itself.
"""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import quote

from rom_hub_sdk import FetchFile, FetchPlan, ImportProvider, SearchProvider, SearchResult

from . import platforms
from .parse import Row, parse_rows

SITE = "https://lolroms.com"
SEARCH_CAP = 500   # lolroms returns at most this many rows per search


class LolromsError(RuntimeError):
    """A failure worth showing the operator as is."""


def _words(text: str) -> list[str]:
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().casefold()
    return [w for w in re.split(r"[^a-z0-9]+", folded) if w]


def _matches(query_words: list[str], title: str) -> bool:
    title_words = set(_words(title))
    return all(w in title_words or any(t.startswith(w) for t in title_words) for w in query_words)


def _in_folders(row: Row, folders: tuple[str, ...], subfolders: bool) -> bool:
    """True when the file sits in one of `folders`.

    Without `subfolders`, only files directly in the folder count. With it,
    files in subfolders count too, except a subfolder that is itself another
    platform's folder (Mega CD and 32X live inside the Mega Drive folder).
    """
    parent = row.folder
    for folder in folders:
        if parent == folder:
            return True
        if subfolders and parent.startswith(folder + "/"):
            owner = platforms.platform_of(row.path)
            if owner is None or folder in platforms.FOLDERS.get(owner, ()):
                return True
    return False


def _get(ctx, url: str, params: dict | None = None) -> str:
    response = ctx.http.get(url, params=params)
    if response.status_code != 200:
        raise LolromsError(f"lolroms.com answered {response.status_code} for {url}")
    return response.text


class Search(SearchProvider):
    def search(self, query: str, platform: str | None, limit: int) -> list[SearchResult]:
        query = (query or "").strip()
        query_words = _words(query)
        if not query_words:
            return []

        wanted: str | None = None
        folders: tuple[str, ...] = ()
        if platform:
            wanted = platforms.canonical(platform)
            if wanted is None:
                # lolroms has no folder for this platform (or the table does not
                # know it yet): there is nothing here to find, which is an empty
                # answer rather than an error. ROMarr asks every search plugin,
                # so an error here would be logged on every search for, say, Switch.
                return []
            folders = platforms.FOLDERS[wanted]

        subfolders = bool(self.ctx.config.get("include_subfolders", False))
        rows, _ = parse_rows(_get(self.ctx, SITE + "/", {"q": query}))
        capped = len(rows) >= SEARCH_CAP

        picked: list[Row] = []
        seen: set[str] = set()

        def take(row: Row) -> None:
            if row.path in seen or row.partial or row.title.startswith("[BIOS]"):
                return
            if folders and not _in_folders(row, folders, subfolders):
                return
            seen.add(row.path)
            picked.append(row)

        for row in rows:
            take(row)

        if capped and folders and len(picked) < limit:
            for folder in folders:
                listing, _ = parse_rows(_get(self.ctx, SITE + "/" + quote(folder, safe="/")))
                for row in listing:
                    if _matches(query_words, row.title):
                        take(row)

        results = []
        for row in picked[: max(limit, 0)]:
            label = wanted or platforms.platform_of(row.path)
            extra = {"path": row.path, "href": row.href, "date": row.date, "folder": row.folder}
            results.append(SearchResult(
                source_id=row.path,
                title=row.title,
                platform=label,
                size_bytes=row.size_bytes,
                url=SITE + row.href,
                extra=extra,
            ))
        return results


class Importer(ImportProvider):
    def plan(self, result: SearchResult) -> FetchPlan:
        path = (result.extra.get("path") or result.source_id or "").strip()
        if not path.startswith("/") or "/../" in path or path.endswith("/.."):
            raise LolromsError(f"not a lolroms file path: {path!r}")
        platform = platforms.canonical(result.platform) or platforms.platform_of(path)
        if platform is None:
            raise LolromsError(
                f"{path!r} is not in a folder this plugin maps to a platform, so it "
                "cannot be filed; pick the platform when searching"
            )
        href = result.extra.get("href") or quote(path, safe="/")
        filename = path.rsplit("/", 1)[-1]
        return FetchPlan(
            files=[FetchFile(url=SITE + href, filename=filename)],
            platform=platform,
        )
