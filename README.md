# romarr-lolroms

A [ROM Hub](https://github.com/BlizzHacker/rom-hub) plugin that lets
[ROMarr](https://github.com/BlizzHacker/romarr) search [lolroms.com](https://lolroms.com)
and grab files from it, like any other ROMarr source.

- **Search:** uses lolroms' own site search, so one small request per search.
  Results are kept to the folder of the platform you searched (Game Boy Advance
  results only come from `Nintendo/Game Boy Advance`, and so on).
- **Import:** hands ROMarr the file's lolroms address. ROMarr downloads it, checks
  it against its DATs and files it in your library. The plugin never downloads
  anything itself.

For a complete mirror of the site, use [rom-sync](https://github.com/sireteanu/rom-sync)
instead: this plugin is for grabbing single games through ROMarr.

## Install

In ROMarr: **Hub → Plugins**, add this repository by URL
(`https://github.com/sireteanu/romarr-lolroms`), then make sure the card says
**Enabled**.

Plugins only take part in search once ROMarr has a **ROM Hub** download client:
**Settings → Download Clients → Add → ROM Hub**, with a writable staging folder
such as `/downloads/rom-hub`. Test and save.

From a shell with ROM Hub installed (ROMarr's Docker image has it):

    rom-hub plugin install https://github.com/sireteanu/romarr-lolroms
    rom-hub search "metroid fusion"

## Settings

| Setting | Default | What it does |
|---|---|---|
| `include_subfolders` | off | Also match files in a platform folder's subfolders: translations (`T-En`), hacks, re-colored and MSU-1 sets. A subfolder that is another platform's own folder (Mega CD and 32X inside Mega Drive) is never mixed in. |

## How it works

- **Search** asks `https://lolroms.com/?q=<title>`. That page lists matching files
  across the whole site with their date and size. lolroms stops at 500 results,
  newest first, so for a broad title (say, "mario") older files for your
  platform can fall off the end. When that happens and you picked a platform,
  the plugin also reads that platform's folder listing and matches the title
  there, so nothing is missed.
- **Platforms** come from a table in [`lolroms_plugin/platforms.py`](lolroms_plugin/platforms.py),
  read from the live site on 2026-12-12. It uses the platform ids ROM Hub plugins
  receive (RomM-style slugs) plus ROMarr's and RomM's other spellings. A platform
  lolroms doesn't carry (or the table doesn't know yet) returns no results rather
  than an error, because ROMarr asks every search plugin on every search.
- **Skipped:** files still being uploaded on lolroms' side (`.!qB`, `.part`, …) and
  `[BIOS]` files.
- **Without a platform** a search returns everything that matches, labelled by
  folder. A file in a folder the table doesn't map (for example FBNeo's per-system
  sets) is shown but can't be imported, because the plugin won't guess where to
  file it.

## Permissions

The plugin asks ROM Hub for `lolroms.com` only. ROM Hub enforces that list for
every request and every download address the plugin returns. The plugin uses
only Python's standard library and the ROM Hub SDK.

## Terms

lolroms.com hosts copies of commercial games. Whether you may download a given
file depends on where you live and whether you own the original. This plugin
only finds and requests files; what you download is your responsibility.

## Development

    python -m pip install -r requirements-dev.txt
    python -m pytest -q

The tests run offline against pages recorded from the live site. Every push to
`main` runs them, and when `version` in `manifest.toml` is new, tags and
publishes a release with that version's [CHANGELOG](CHANGELOG.md) section.

## Credits

- [ROMarr](https://github.com/BlizzHacker/romarr) and [ROM Hub](https://github.com/BlizzHacker/rom-hub)
  by BlizzHacker (MIT): the host this plugin runs in.
- The lolroms page layout notes come from [rom-sync](https://github.com/sireteanu/rom-sync).

MIT licensed, see [LICENSE](LICENSE).
