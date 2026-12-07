# One wording per template: apply the chosen final form to every copy, write ops for the changed keys.
import json, re
from pathlib import Path
R = Path(r"G:\GameDev\speculative-markets\.claude\worktrees\focused-benz-957276\runs\rewrite")
INV = re.compile(r"^(Buildings making \$\w+\$ gain \[concept_throughput\] while \[concept_spec_investor_interest\]) in it is high, and lose it while interest is low\.$")
changed = {}
for d in sorted((R/"batches").iterdir()):
    fp = d/"final.json"
    if not fp.exists(): continue
    o = json.loads((d/"orig.json").read_text(encoding="utf-8")); f = json.loads(fp.read_text(encoding="utf-8")); n = 0
    for k, v in o.items():
        new = f[k]
        m = INV.match(v)
        if m: new = m.group(1) + " in the good is high, and lose throughput while interest is low."
        elif v.startswith("Buildings making $") and "while investors favor or shun it" in v: new = v
        elif k.startswith("SPEC_NAME_PW_TT_"): new = re.sub(r"growing while .*? is our speciality#!$", "growing while we keep this speciality#!", f[k])
        elif k.startswith("SPEC_PURSUE_LEFT_"): new = re.sub(r"We promised to keep (it|this trade for|[A-Z][a-z]+ [A-Z][a-z]+ for) #v", "We promised to keep this speciality for #v", f[k])
        if new != f[k]: f[k] = new; changed[k] = (new, new == v); n += 1
    if n:
        bk = d/"final_pre_consist.json"
        if not bk.exists(): bk.write_text(fp.read_text(encoding="utf-8"), encoding="utf-8")
        fp.write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf-8")
        print(d.name, n)
ops = [{"op": "set", "path": f"edits/{k}", "data": {"text": t, "kept": same, "at": 1796700000000}} for k, (t, same) in changed.items()]
for i in range(0, len(ops), 50):
    (R/f"consist_ops_{i//50+1}.json").write_text(json.dumps(ops[i:i+50], ensure_ascii=False), encoding="utf-8")
print(len(ops), "ops")
