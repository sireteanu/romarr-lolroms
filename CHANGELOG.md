# Changelog

## [0.1.0] - 2026-12-12

### New
- Search lolroms.com from ROMarr (ROM Hub `search`): uses the site's own search, keeps only the
  platform's folder, and reads the platform's folder listing when the site's 500-result limit
  is reached.
- Import (ROM Hub `importer`): hands ROMarr the file's lolroms address; ROMarr downloads,
  checks and files it.
- Platform table for about 110 platforms, read from the live site on 2026-12-12, with ROMarr's
  and RomM's alternative spellings.
- Setting `include_subfolders`: also match translations, hacks, re-colored and MSU-1 subfolders.
