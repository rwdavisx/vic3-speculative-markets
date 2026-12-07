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


def export():
    rows = [[m[1], m[3], kind(m[1])] for m in map(LINE.match, FILE.read_text(encoding="utf-8").splitlines()) if m]
    out = ROOT / "runs/text_editor/strings.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    print(len(rows), "strings ->", out)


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
