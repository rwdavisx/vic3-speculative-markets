# How often the game's English uses each phrase.  Usage: count.py "phrase" ...
import re, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1])); from game_path import GAME
text = "\n".join(f.read_text(encoding='utf-8-sig', errors='ignore') for f in (GAME / "localization/english").rglob("*.yml")).lower()
for p in sys.argv[1:]:
    print(f"{len(re.findall(r'\b' + re.escape(p.lower()) + r'\b', text)):5}  {p}")
