"""The text editor page (tools/text_editor/index.html) and text/english.yml.

export: writes runs/text_editor/strings.json, every string with its kind, for the page.
pull FILE: applies the page's edits (a JSON object of key -> text, as saved in its db) to text/english.yml.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "text/english.yml"
LINE = re.compile(r'^ ([A-Za-z0-9_.\-]+):(\d*) "(.*)"\s*$')


def kind(k):
    l = k.lower()
    if re.search(r"\.\d+(\.|$)", l): return "Events"
    if l.startswith("notification_"): return "Toasts"
    if l.startswith("concept_"): return "Concepts"
    if re.match(r"spec_(news|story)", l): return "News and stories"
    if re.match(r"(spec_(name|house|hist|lhist|nhist)|country_spec)", l): return "Exchange names and histories"
    if re.search(r"(^|_)(tt|desc|tooltip|tip|why|how|explain)(_|\d|$)", l): return "Tooltips"
    return "Windows and labels"


AREAS = [("gui/spec_market_tab", "Finance window"), ("gui/topbar", "top bar"), ("gui/topfrontend", "alert row"),
         ("gui/goods_panel", "goods panel"), ("gui/spec_goods_panel", "goods panel"), ("gui/interest_group_panel", "interest group panel"),
         ("gui/map_markers", "map"), ("gui/journal", "journal"), ("gui/spec_journal", "journal"), ("gui/information_panel_bar", "sidebar"),
         ("gui/", "a window"), ("events/", "event"), ("common/laws", "law"), ("common/law_groups", "law group"),
         ("common/scripted_buttons", "button"), ("common/diplomatic_actions", "diplomatic action"), ("common/journal_entries", "journal entry"),
         ("common/static_modifiers", "modifier"), ("common/modifier_type_definitions", "modifier"), ("common/game_concepts", "concept"),
         ("common/alert_types", "alert"), ("common/messages", "toast"), ("common/technology", "technology"), ("common/game_rules", "game rule"),
         ("common/power_bloc", "power bloc principle"), ("common/character_traits", "character trait"), ("common/treaty", "treaty article"),
         ("common/buildings", "building"), ("common/ideologies", "ideology"), ("common/customizable_localization", "text picked by script"),
         ("common/", "effect or condition tooltip")]


def where(keys, loc):
    """For each key: where in the game it shows, from the files that name it, or the strings that include it."""
    MOD, out = ROOT / "mod", {k: [] for k in keys}
    for f in MOD.rglob("*"):
        rel = f.relative_to(MOD).as_posix()
        if not f.is_file() or f.suffix not in (".txt", ".gui") or rel.startswith("localization"):
            continue
        area = next(a for p, a in AREAS if rel.startswith(p)) if any(rel.startswith(p) for p, _ in AREAS) else rel
        for w in set(re.findall(r"[A-Za-z0-9_.\-]+", f.read_text(encoding="utf-8-sig", errors="replace"))) & out.keys():
            if area not in out[w]:
                out[w].append(area)
    for k in keys:  # named by the game's convention: an event's id.t/.d/.a, a button's or a modifier's name_desc
        if not out[k]:
            m = re.match(r"^(.+\.\d+)\.", k) or re.match(r"^(.+?)_(desc|tt|tooltip|name|title|effect|short|long|text)$", k)
            if m and out.get(m[1]):
                out[k] = [a if a.startswith("description of") else f"description of {m[1]}, {a}" for a in out[m[1]][:1]] \
                    if not re.match(r"^.+\.\d+$", m[1]) else out[m[1]]
    for k, t in loc.items():  # included in another string, as $key$ or a concept
        for w in set(re.findall(r"\$([A-Za-z0-9_.\-]+)\$|\[(concept_\w+)\]", t)):
            w = w[0] or w[1]
            if w in out and w != k and len(out[w]) < 4 and not out[w]:
                out[w].append(f"inside {k}")
    return out


def vanilla_names(rows):
    """The game's own text for keys our strings name but do not define: concepts, technologies, $keys$."""
    from game_path import GAME
    van = {}
    for f in (GAME / "localization/english").rglob("*.yml"):
        for m in re.finditer(r'^\s+([\w.\-]+):\d*\s+"(.*)"\s*$', f.read_text(encoding="utf-8-sig", errors="replace"), re.M):
            van.setdefault(m[1], m[2])
    ours, want = {r[0] for r in rows}, set()
    for _, t, *_ in rows:
        want |= {a or b or c for a, b, c in re.findall(r"\[(concept_\w+)\]|\$([\w.\-]+)\$|Get\w+\('([\w.\-]+)'\)", t)}
    names = {}
    for k in sorted(want - ours):
        v = van.get(k)
        for _ in range(3):  # a name that is itself $another_key$
            m = v and re.fullmatch(r"\$([\w.\-]+)\$", v)
            v = van.get(m[1]) if m else v
        if v and len(v) < 80:
            names[k] = v
    return names


PARTS = {"generate": "Credit Policy, confidence, booms and panics", "journal": "Financial Markets journal entry",
         "market_tab": "Finance window", "hero": "Speculation tab, top row", "concepts": "Concepts (hover links and the concept browser)",
         "levers": "Restrain and Encourage on goods", "stories": "Small market story events", "notify": "Toasts",
         "movements": "Political movements stirred by panics and manias", "vanilla_ties": "Trade policy, finance techs and debt feeding the market",
         "companies": "Companies and Financial Districts", "company_section": "Companies section of the Speculation tab",
         "centres": "Exchanges, rankings, the Hall and charters", "market_visual": "Trade shares by Investor Interest",
         "goods_panel": "Investor Interest in the goods panel", "depression": "The Long Depression", "tech_ties": "Finance technology tooltips",
         "cycle": "Lending Standards and the credit cycle", "ig_stances": "Interest group stances on goods",
         "power_bloc": "Financial Integration (power blocs)", "foreign_loans": "Loans Between Powers", "monetary": "Monetary Standard laws"}


def export():
    rows = [[m[1], m[3], kind(m[1])] for m in map(LINE.match, FILE.read_text(encoding="utf-8").splitlines()) if m]
    w = where([r[0] for r in rows], {r[0]: r[1] for r in rows})
    src = ROOT / "runs/text_editor/sources.json"  # written by generate.py
    src = json.loads(src.read_text(encoding="utf-8")) if src.exists() else {}
    rows = [r + [", ".join(w[r[0]][:3]), PARTS.get(src.get(r[0]), "Other")] for r in rows]
    out = ROOT / "runs/text_editor/strings.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    names = vanilla_names(rows)
    (out.parent / "names.json").write_text(json.dumps(names, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(rows), "strings,", sum(1 for r in rows if not r[3]), "with no place found,", len(names), "game terms ->", out.parent)


def pull(path):
    edits = json.loads(Path(path).read_text(encoding="utf-8"))
    lines, done = FILE.read_text(encoding="utf-8").splitlines(), 0
    for i, l in enumerate(lines):
        m = LINE.match(l)
        if m and m[1] in edits and edits[m[1]] != m[3]:
            lines[i] = f' {m[1]}:{m[2]} "{edits[m[1]]}"'
            done += 1
    FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(done, "strings changed of", len(edits), "edits;", len(set(edits) - {m[1] for m in map(LINE.match, lines) if m}), "unknown keys")


if __name__ == "__main__":
    export() if sys.argv[1] == "export" else pull(sys.argv[2])
