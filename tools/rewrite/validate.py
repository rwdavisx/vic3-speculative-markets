# Checks a batch of rewrites against the originals: game code unchanged, colour marks paired, no colon, semicolon or dash.
import json, re, sys, pathlib
orig = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
new = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
CODE = re.compile(r"\[[^\]]*\]|\$[A-Za-z0-9_.]+(?:\|[A-Za-z0-9%+=*]*)?\$|@[A-Za-z0-9_]+!")
TOK = re.compile(r"\[[^\]]*\]|\$[^$\s]+\$|#[A-Za-z_]+(?::\S*)?\s?|#!|@[A-Za-z0-9_]+!")
styles = lambda t: len(re.findall(r"#[A-Za-z]", CODE.sub("", t))) - CODE.sub("", t).count("#!")
bad = 0
for k, t in new.items():
    o, p = orig.get(k), []
    if o is None: p.append("unknown key")
    elif sorted(CODE.findall(o)) != sorted(CODE.findall(t)): p.append(f"code {sorted(set(CODE.findall(o)) ^ set(CODE.findall(t)))}")
    if o is not None and styles(o) != styles(t): p.append("colour marks unpaired")
    b = TOK.sub(" ", t)
    if re.search(r"[A-Za-z)] ?:(?!\d)", b) or ";" in b or re.search(r"[—–]| - ", b): p.append("colon, semicolon or dash")
    if '"' in t and '"' not in (o or ""): p.append("new quote mark")
    if p: bad += 1; print(k, "|", "; ".join(p))
print(f"{len(new)} checked, {bad} with problems, {sum(new[k] != orig.get(k) for k in new)} changed")
