"""Offline tests: recorded lolroms pages, a fake ROM Hub context."""

from __future__ import annotations

from pathlib import Path

import pytest
from rom_hub.manifest import load_manifest as parse_manifest
from rom_hub_sdk import HttpResponse, PluginContext, SearchResult

from lolroms_plugin import platforms
from lolroms_plugin.parse import parse_rows, parse_size
from lolroms_plugin.search import Importer, LolromsError, Search

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"


class FakeHttp:
    def __init__(self, pages: dict[str, str], status: int = 200):
        self.pages = pages
        self.status = status
        self.calls: list[tuple[str, dict]] = []

    def get(self, url, params=None, headers=None):
        self.calls.append((url, dict(params or {})))
        key = url + ("?q=" + params["q"] if params and "q" in params else "")
        for prefix, body in self.pages.items():
            if key == prefix or (prefix.endswith("*") and key.startswith(prefix[:-1])):
                return HttpResponse(status_code=self.status, text=body)
        return HttpResponse(status_code=404, text="")


def ctx(pages, config=None, status=200):
    return PluginContext(config=config or {}, http=FakeHttp(pages, status))


def page(name):
    return (FIX / name).read_text()


# --- manifest -------------------------------------------------------------

def test_manifest_is_accepted_by_rom_hub():
    m = parse_manifest(ROOT / "manifest.toml")
    assert m.slug == "lolroms"
    assert set(m.capabilities) == {"search", "importer"}
    assert m.network == ["lolroms.com"]


def test_manifest_version_matches_package():
    import lolroms_plugin
    m = parse_manifest(ROOT / "manifest.toml")
    assert m.version == lolroms_plugin.__version__


# --- parsing ----------------------------------------------------------------

def test_parse_search_page_rows_and_folders():
    rows, folders = parse_rows(page("search_zoocube.html"))
    assert len(rows) == 8
    assert folders == ["Nintendo/Game Boy Advance/Multiboot"]
    gc = rows[2]
    assert gc.path == "/Nintendo/GameCube/ZooCube (USA).7z"
    assert gc.title == "ZooCube (USA)"
    assert gc.folder == "Nintendo/GameCube"
    assert gc.date == "2026-08-02"
    assert gc.size_bytes == int(1.1 * 1024**3)
    assert rows[1].partial


def test_parse_listing_ignores_nav_and_sort_links():
    rows, folders = parse_rows(page("listing_gba.html"))
    assert [r.title for r in rows] == [
        "Mario Kart - Super Circuit (USA)",
        "Super Mario Advance (USA, Europe)",
        "Zone of the Enders - The Fist of Mars (USA)",
    ]
    assert folders == ["Nintendo/Game Boy Advance/e-Reader", "Nintendo/Game Boy Advance/T-En"]


@pytest.mark.parametrize("text,expected", [
    ("2026-05-24 • 850 KB", 850 * 1024),
    ("2026-11-30 • 358.5 MB", int(358.5 * 1024**2)),
    ("900 B", 900),
    ("2026-05-24", None),
])
def test_parse_size(text, expected):
    assert parse_size(text) == expected


# --- platforms --------------------------------------------------------------

def test_aliases_resolve():
    assert platforms.canonical("genesis-slash-megadrive") == "genesis"
    assert platforms.canonical("turbografx16--1") == "tg16"
    assert platforms.canonical("APPLE2") == "appleii"
    assert platforms.canonical("switch") is None


def test_every_alias_points_at_a_folder():
    for alias, target in platforms.ALIASES.items():
        assert target in platforms.FOLDERS, alias


def test_platform_of_prefers_the_longest_folder():
    assert platforms.platform_of("/SEGA/Mega Drive - Genesis/32X/Knuckles Chaotix (Japan, USA).7z") == "sega32"
    assert platforms.platform_of("/SEGA/Mega Drive - Genesis/Sonic (USA).7z") == "genesis"
    assert platforms.platform_of("/Arcade/FBNeo/gba/zoocube.7z") is None


# --- search -----------------------------------------------------------------

SEARCH_URL = "https://lolroms.com/"


def test_search_for_a_platform_keeps_only_its_folder():
    c = ctx({SEARCH_URL + "?q=zoocube": page("search_zoocube.html")})
    results = Search(c).search("zoocube", "gba", 20)
    assert [r.title for r in results] == ["ZooCube (Europe) (En,Fr,De,Es,It)", "ZooCube (Japan)"]
    r = results[1]
    assert r.platform == "gba"
    assert r.source_id == "/Nintendo/Game Boy Advance/ZooCube (Japan).7z"
    assert r.url == "https://lolroms.com/Nintendo/Game%20Boy%20Advance/ZooCube%20%28Japan%29.7z"
    assert r.size_bytes == 864 * 1024
    assert c.http.calls == [(SEARCH_URL, {"q": "zoocube"})]


def test_search_with_subfolders_adds_translations():
    c = ctx({SEARCH_URL + "?q=zoocube": page("search_zoocube.html")}, {"include_subfolders": True})
    titles = [r.title for r in Search(c).search("zoocube", "gba", 20)]
    assert "ZooCube (Japan) [T-En]" in titles


def test_search_without_platform_labels_by_folder_and_skips_partials():
    c = ctx({SEARCH_URL + "?q=zoocube": page("search_zoocube.html")})
    results = Search(c).search("zoocube", None, 20)
    by_title = {(r.title, r.platform) for r in results}
    assert ("ZooCube (USA)", "ngc") in by_title
    assert ("zoocube", None) in by_title          # FBNeo set: listed, not filed under a guess
    assert not any(r.source_id.endswith(".!qB") for r in results)


def test_search_respects_limit():
    c = ctx({SEARCH_URL + "?q=zoocube": page("search_zoocube.html")})
    assert len(Search(c).search("zoocube", None, 2)) == 2


def test_unmapped_platform_is_an_empty_answer_without_a_request():
    c = ctx({})
    assert Search(c).search("zelda", "switch", 10) == []
    assert c.http.calls == []


def test_blank_query_makes_no_request():
    c = ctx({})
    assert Search(c).search("  ", "gba", 10) == []
    assert c.http.calls == []


def test_capped_search_falls_back_to_the_platform_listing():
    c = ctx({
        SEARCH_URL + "?q=mario": page("search_capped.html"),
        "https://lolroms.com/Nintendo/Game%20Boy%20Advance": page("listing_gba.html"),
    })
    results = Search(c).search("mario", "gba", 20)
    assert [r.title for r in results] == [
        "Mario Kart - Super Circuit (USA)",
        "Super Mario Advance (USA, Europe)",
    ]
    assert c.http.calls[1][0] == "https://lolroms.com/Nintendo/Game%20Boy%20Advance"


def test_site_error_is_raised_not_hidden():
    c = ctx({SEARCH_URL + "?q=zoocube": "busy"}, status=503)
    with pytest.raises(LolromsError, match="503"):
        Search(c).search("zoocube", "gba", 10)


# --- import -----------------------------------------------------------------

def _result(**kw):
    base = dict(source_id="/Nintendo/Game Boy Advance/ZooCube (Japan).7z", title="ZooCube (Japan)",
                platform="gba", extra={"path": "/Nintendo/Game Boy Advance/ZooCube (Japan).7z",
                                       "href": "/Nintendo/Game%20Boy%20Advance/ZooCube%20%28Japan%29.7z"})
    base.update(kw)
    return SearchResult(**base)


def test_import_plans_one_file_on_lolroms():
    plan = Importer(ctx({})).plan(_result())
    assert plan.platform == "gba"
    assert len(plan.files) == 1
    f = plan.files[0]
    assert f.url == "https://lolroms.com/Nintendo/Game%20Boy%20Advance/ZooCube%20%28Japan%29.7z"
    assert f.filename == "ZooCube (Japan).7z"
    assert f.size_bytes is None       # the site's size is rounded; let the host measure


def test_import_rebuilds_the_url_when_href_is_missing():
    plan = Importer(ctx({})).plan(_result(extra={}))
    assert plan.files[0].url == "https://lolroms.com/Nintendo/Game%20Boy%20Advance/ZooCube%20%28Japan%29.7z"


def test_import_files_by_folder_when_platform_is_missing():
    plan = Importer(ctx({})).plan(_result(platform=None))
    assert plan.platform == "gba"


def test_import_refuses_an_unmapped_folder():
    with pytest.raises(LolromsError, match="not in a folder"):
        Importer(ctx({})).plan(_result(source_id="/Arcade/FBNeo/gba/zoocube.7z", platform=None,
                                       extra={"path": "/Arcade/FBNeo/gba/zoocube.7z"}))


@pytest.mark.parametrize("bad", ["relative/path.7z", "/Nintendo/../etc/passwd", "https://evil.test/x.7z"])
def test_import_refuses_odd_paths(bad):
    with pytest.raises(LolromsError):
        Importer(ctx({})).plan(_result(source_id=bad, extra={"path": bad}))
