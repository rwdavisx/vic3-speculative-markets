"""Locate Victoria 3, its settings and an independent workspace for disposable games."""
import os
from pathlib import Path

LIBRARIES = ("G:/SteamLibrary", "C:/Program Files (x86)/Steam")
_FOUND = [Path(p) / "steamapps" for p in LIBRARIES if (Path(p) / "steamapps/common/Victoria 3/game").is_dir()]
_STEAMAPPS = _FOUND[0] if _FOUND else Path(LIBRARIES[0]) / "steamapps"
ROOT = Path(os.environ.get("VIC3_DIR") or _STEAMAPPS / "common/Victoria 3")  # holds game/ and binaries/
GAME = ROOT / "game"
BINARIES = ROOT / "binaries"
WORKSHOP = Path(os.environ.get("VIC3_WORKSHOP") or ROOT.resolve().parent.parent / "workshop/content/529340")


def documents(home):
    if directory := os.environ.get("VIC3_USER_DIR"):
        return Path(directory).expanduser().resolve()
    relative = Path("Documents/Paradox Interactive/Victoria 3")
    local = home / relative
    cloud = Path(os.environ.get("OneDrive") or home / "OneDrive") / relative
    return cloud if (cloud / "pdx_settings.json").is_file() else local


def test_work(project):
    if work := os.environ.get("SPEC_TEST_WORK"):
        return Path(work).expanduser().resolve()
    # Preserve existing observer seeds and simulator caches in older workspaces.
    old = project.parent / "_claude_scratch/vic"
    return old if old.is_dir() else project / "build_scratch/vic"


DOCS = documents(Path.home())
WORK = test_work(Path(__file__).resolve().parents[1])
