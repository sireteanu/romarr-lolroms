"""Read lolroms.com pages.

Search results and folder listings share one layout, read from the live site
on 2026-12-12:

    <div class="list">
      <div class="row"><a href="/Nintendo/Game%20Boy%20Advance/e-Reader">e-Reader</a></div>
      <div class="row"><a href="/Nintendo/Game%20Boy%20Advance/ZooCube%20%28Japan%29.7z">ZooCube (Japan)</a>
        <span class="file-meta">2026-05-24 • 850 KB</span></div>
    </div>

A row with a `file-meta` span is a file; a row without one is a folder.
Search pages show the file name with its extension as the link text; folder
pages show it without. Only the standard library is used: ROM Hub runs a
plugin in a sandbox with nothing else installed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import unquote

# Files that are still being written on lolroms' side (qBittorrent, browsers).
PARTIAL_SUFFIXES = (".!qb", ".part", ".tmp", ".crdownload", ".aria2")

# Archive and image extensions stripped from a title. Anything else stays, so
# a title never loses part of a name that only looks like an extension.
TITLE_EXTENSIONS = (
    ".7z", ".zip", ".rar", ".chd", ".iso", ".cso", ".rvz", ".wua", ".wbfs",
    ".pkg", ".nsp", ".xci", ".cia", ".3ds", ".nds", ".gba", ".gbc", ".gb",
)

_SIZE = re.compile(r"([\d.,]+)\s*([KMGT]?i?B)\b", re.IGNORECASE)
_UNITS = {"b": 1, "kb": 1024, "mb": 1024**2, "gb": 1024**3, "tb": 1024**4}


@dataclass(frozen=True)
class Row:
    """One file row: `path` is decoded, `href` is exactly what the site linked."""

    href: str
    path: str
    text: str
    meta: str

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]

    @property
    def folder(self) -> str:
        return self.path.strip("/").rsplit("/", 1)[0] if "/" in self.path.strip("/") else ""

    @property
    def title(self) -> str:
        name = self.name
        low = name.lower()
        for ext in TITLE_EXTENSIONS:
            if low.endswith(ext):
                return name[: -len(ext)]
        return name

    @property
    def date(self) -> str:
        m = re.search(r"\d{4}-\d{2}-\d{2}", self.meta)
        return m.group(0) if m else ""

    @property
    def size_bytes(self) -> int | None:
        return parse_size(self.meta)

    @property
    def partial(self) -> bool:
        return self.name.lower().endswith(PARTIAL_SUFFIXES)


def parse_size(text: str) -> int | None:
    """'850 KB' -> 870400. The site rounds, so this is approximate."""
    m = _SIZE.search(text or "")
    if not m:
        return None
    try:
        number = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    unit = m.group(2).lower().replace("i", "")
    return int(number * _UNITS.get(unit, 1))


class _Rows(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[Row] = []
        self.folders: list[str] = []
        self._depth = 0           # div nesting inside the current row
        self._href: str | None = None
        self._in_a = False
        self._in_meta = False
        self._text: list[str] = []
        self._meta: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "div":
            if self._depth:
                self._depth += 1
            elif "row" in classes:
                self._depth = 1
                self._href, self._text, self._meta = None, [], []
        elif self._depth and tag == "a" and self._href is None:
            self._href = a.get("href") or ""
            self._in_a = True
        elif self._depth and tag == "span" and "file-meta" in classes:
            self._in_meta = True

    def handle_endtag(self, tag):
        if tag == "a":
            self._in_a = False
        elif tag == "span":
            self._in_meta = False
        elif tag == "div" and self._depth:
            self._depth -= 1
            if not self._depth:
                self._finish()

    def handle_data(self, data):
        if self._in_a:
            self._text.append(data)
        elif self._in_meta:
            self._meta.append(data)

    def _finish(self) -> None:
        href = self._href or ""
        if not href.startswith("/") or "?" in href or "#" in href:
            return
        path = unquote(href)
        if self._meta:
            self.rows.append(Row(href=href, path=path, text="".join(self._text).strip(),
                                 meta=" ".join("".join(self._meta).split())))
        else:
            self.folders.append(path.strip("/"))


def parse_rows(html: str) -> tuple[list[Row], list[str]]:
    """(file rows, folder paths) in page order."""
    p = _Rows()
    p.feed(html)
    p.close()
    return p.rows, p.folders
