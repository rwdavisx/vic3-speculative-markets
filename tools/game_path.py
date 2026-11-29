"""Where Victoria 3 is installed on this machine: VIC3_DIR if set, else the first Steam library below that has it."""
import os
from pathlib import Path

LIBRARIES = ("G:/SteamLibrary", "C:/Program Files (x86)/Steam")
_FOUND = [Path(p) / "steamapps" for p in LIBRARIES if (Path(p) / "steamapps/common/Victoria 3/game").is_dir()]
_STEAMAPPS = _FOUND[0] if _FOUND else Path(LIBRARIES[0]) / "steamapps"
ROOT = Path(os.environ.get("VIC3_DIR") or _STEAMAPPS / "common/Victoria 3")  # holds game/ and binaries/
GAME = ROOT / "game"
BINARIES = ROOT / "binaries"
WORKSHOP = ROOT.parents[1] / "workshop/content/529340"  # subscribed Workshop mods
