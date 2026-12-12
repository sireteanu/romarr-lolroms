"""Which lolroms folders hold which platform.

Keys are the platform ids ROM Hub plugins receive: RomM-style slugs, which is
what ROMarr translates its own platform ids into before searching. A few
ROMarr ids that are passed through untranslated are listed as aliases.

Values are folder paths on lolroms.com exactly as the site shows them
(decoded, no trailing slash). The first folder listed for a platform is its
main set; a platform can own more than one folder.

The table was read from the live site on 2026-12-12. A folder lolroms renames
or adds later needs a line here; a platform missing here is refused by name
rather than guessed.
"""

from __future__ import annotations

FOLDERS: dict[str, tuple[str, ...]] = {
    # Nintendo
    "nes": ("Nintendo/Nintendo Entertainment System/NES2.0",),
    "famicom": ("Nintendo/Nintendo Entertainment System/NES2.0",),
    "fds": ("Nintendo/Nintendo Entertainment System/Disk System",),
    "snes": ("Nintendo/Super Famicom",),
    "sfam": ("Nintendo/Super Famicom",),
    "satellaview": ("Nintendo/Super Famicom/Satellaview",),
    "sufami-turbo": ("Nintendo/Super Famicom/SuFami Turbo",),
    "gb": ("Nintendo/Game Boy",),
    "gbc": ("Nintendo/Game Boy Color",),
    "gba": ("Nintendo/Game Boy Advance",),
    "n64": ("Nintendo/Nintendo 64",),
    "nds": ("Nintendo/DS/Decrypted",),
    "nintendo-dsi": ("Nintendo/DSi (Decrypted)",),
    "3ds": ("Nintendo/3DS",),
    "ngc": ("Nintendo/GameCube",),
    "wii": ("Nintendo/Wii",),
    "wiiu": ("Nintendo/Wii U",),
    "virtualboy": ("Nintendo/Virtual Boy",),
    "pokemon-mini": ("Nintendo/Pokémon Mini",),
    "g-and-w": ("Nintendo/Game & Watch",),
    # Sega
    "genesis": ("SEGA/Mega Drive - Genesis",),
    "sega32": ("SEGA/Mega Drive - Genesis/32X",),
    "segacd": ("SEGA/Mega Drive - Genesis/Mega CD",),
    "sms": ("SEGA/Master System - Mark III",),
    "gamegear": ("SEGA/Game Gear",),
    "sg1000": ("SEGA/SG-1000 - SC-3000",),
    "saturn": ("SEGA/Saturn",),
    "dc": ("SEGA/DreamCast",),
    "sega-pico": ("SEGA/PICO",),
    "naomi": ("SEGA/Naomi",),
    "naomi2": ("SEGA/Naomi 2",),
    # Sony
    "psx": ("Sony - PlayStation",),
    "ps2": ("Sony - PlayStation 2",),
    "ps3": ("Sony - PlayStation 3 (T-En)",),
    "psp": ("Sony - PlayStation Portable", "Sony - PlayStation Portable/Minis"),
    # Microsoft
    "xbox": ("Microsoft/Xbox",),
    "xbox360": ("Microsoft/Xbox 360/Live Arcade",),
    "msx": ("Microsoft/MSX",),
    "msx2": ("Microsoft/MSX2",),
    "msx-turbo": ("Microsoft/MSX Turbo-R (T-En)",),
    # Atari
    "atari2600": ("Atari/2600",),
    "atari5200": ("Atari/5200",),
    "atari7800": ("Atari/7800",),
    "atari8bit": ("Atari/800",),
    "jaguar": ("Atari/Jaguar",),
    "atari-jaguar-cd": ("Atari/Jaguar CD",),
    "lynx": ("Atari/Lynx",),
    "atari-st": ("Atari/ST",),
    # Commodore
    "c64": ("Commodore/64", "Commodore/64 (Tapes)", "Commodore/64 (PP)"),
    "vic-20": ("Commodore/VIC-20",),
    "c-plus-4": ("Commodore/Plus-4",),
    "amiga": ("Commodore/Amiga",),
    "amiga-cd32": ("Commodore/Amiga CD32",),
    "commodore-cdtv": ("Commodore/Amiga CDTV",),
    # NEC
    "tg16": ("NEC/PC-Engine/TurboGrafx-16",),
    "supergrafx": ("NEC/PC-Engine/SuperGrafx",),
    "turbografx-cd": ("NEC/PC Engine CD",),
    "pc-fx": ("NEC/PC-FX & PC-FXGA",),
    "pc-8800-series": ("NEC/PC88",),
    "pc-9800-series": ("NEC/PC98",),
    # SNK
    "neo-geo-cd": ("SNK - NeoGeo/CD",),
    "neo-geo-pocket": ("SNK - NeoGeo/Pocket",),
    "neo-geo-pocket-color": ("SNK - NeoGeo/Pocket Color",),
    # Arcade
    "arcade": ("Arcade/MAME",),
    # Bandai and Benesse
    "wonderswan": ("Bandai/WonderSwan",),
    "wonderswan-color": ("Bandai/WonderSwan Color",),
    "pocket-challenge-v2": ("Benesse/Pocket Challenge V2",),
    # Computers
    "acpc": ("Amstrad - CPC",),
    "appleii": ("Apple/II",),
    "apple-iigs": ("Apple/IIGS",),
    "mac": ("Apple/Macintosh",),
    "acorn-archimedes": ("Acorn/Archimedes",),
    "zxs": ("Sinclair - ZX Spectrum +3",),
    "sharp-x68000": ("Sharp/X68000",),
    "x1": ("Sharp/X1",),
    "fm-7": ("Fujitsu/FM-7",),
    "fm-towns": ("Fujitsu/FM Towns",),
    "dos": ("IBM - PC & Compatibles",),
    "ti-99": ("Texas Instruments - 99-4A",),
    # Other consoles and handhelds
    "3do": ("Panasonic - 3DO",),
    "philips-cd-i": ("Philips/CD-i",),
    "videopac-g7400": ("Philips/Videopac+",),
    "colecovision": ("ColecoVision",),
    "intellivision": ("Mattel/Intellivision",),
    "vectrex": ("GCE - Vectrex",),
    "odyssey-2": ("Magnavox - Odyssey 2",),
    "fairchild-channel-f": ("Fairchild - Channel F",),
    "astrocade": ("Bally - Astrocade",),
    "arcadia-2001": ("Emerson - Arcadia 2001",),
    "adventure-vision": ("Entex - Adventure Vision",),
    "gamate": ("Bit Corporation - Gamate",),
    "supervision": ("Watara - Supervision",),
    "mega-duck-slash-cougar-boy": ("Welback - Mega Duck",),
    "casio-loopy": ("CASIO/Loopy",),
    "casio-pv-1000": ("CASIO/PV-1000",),
    "epoch-super-cassette-vision": ("Epoch/Super Cassette Vision",),
    "epoch-game-pocket-computer": ("Epoch/Game Pocket Computer",),
    "hartung": ("Hartung - Game Master",),
    "interton-vc-4000": ("Interton - VC 4000",),
    "apf": ("APF/MP-1000",),
    "arduboy": ("Arduboy",),
    "evercade": ("Evercade",),
    "creativision": ("VTech/CreatiVision",),
    "vsmile": ("VTech/V.Smile",),
    "gp32": ("GamePark/GP32",),
    "nuon": ("VM Labs - NUON",),
    "zeebo": ("Zeebo",),
    "ouya": ("Ouya",),
    "playdate": ("Playdate/Catalog", "Playdate/Seasons", "Playdate/Various", "Playdate/itch.io"),
    "leapster": ("LeapFrog/Leapster",),
    "rca-studio-ii": ("RCA - Studio II",),
    "hyperscan": ("Mattel/HyperScan",),
}

# ROMarr and RomM spell some platforms more than one way. Each alias resolves
# to an id in FOLDERS above.
ALIASES: dict[str, str] = {
    "genesis-slash-megadrive": "genesis",
    "megadrive": "genesis",
    "turbografx16--1": "tg16",
    "pcengine": "tg16",
    "pc-engine": "tg16",
    "turbografx-16-slash-pc-engine-cd": "turbografx-cd",
    "pcenginecd": "turbografx-cd",
    "odyssey-2-slash-videopac-g7000": "odyssey-2",
    "apple2": "appleii",
    "atari800": "atari8bit",
    "atari-8-bit": "atari8bit",
    "sega-32x": "sega32",
    "sega-cd": "segacd",
    "mega-cd": "segacd",
    "dreamcast": "dc",
    "gamecube": "ngc",
    "ps1": "psx",
    "playstation": "psx",
    "neo-geo-pocket-colour": "neo-geo-pocket-color",
    "amstrad-cpc": "acpc",
    "zx-spectrum": "zxs",
    "ms-dos": "dos",
    "pc-dos": "dos",
    "x68000": "sharp-x68000",
    "channel-f": "fairchild-channel-f",
    "bally-astrocade": "astrocade",
    "mame": "arcade",
    "pokemini": "pokemon-mini",
    "game-and-watch": "g-and-w",
}


def canonical(platform: str | None) -> str | None:
    """The FOLDERS key for a platform id, or None when lolroms has no folder for it."""
    if not platform:
        return None
    key = platform.strip().lower()
    key = ALIASES.get(key, key)
    return key if key in FOLDERS else None


def folders_for(platform: str) -> tuple[str, ...]:
    key = canonical(platform)
    return FOLDERS[key] if key else ()


def platform_of(path: str) -> str | None:
    """The platform whose folder holds `path` (a decoded site path), longest folder first.

    Only a file directly inside a platform folder, or in one of its
    subfolders, matches. Used to label results when no platform was asked for.
    """
    clean = path.strip("/")
    best: tuple[int, str] | None = None
    for slug, folders in FOLDERS.items():
        for folder in folders:
            if clean.startswith(folder + "/"):
                if best is None or len(folder) > best[0]:
                    best = (len(folder), slug)
    return best[1] if best else None
