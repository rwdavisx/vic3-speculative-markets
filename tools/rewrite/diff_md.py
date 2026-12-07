import json, re, sys
b = json.load(open(sys.argv[1], encoding='utf-8'))
r = json.load(open(sys.argv[2], encoding='utf-8'))

def plain(s):
    s = re.sub(r"\[AddLocalizationIf\([^\]]*'(\w+)'\)\]", r" (+ optional line \1)", s)
    s = re.sub(r"\[SCOPE\.sC\([^\]]*\]", "{country}", s)
    s = re.sub(r"\[SCOPE\.sGoods\([^\]]*\]", "{goods}", s)
    s = re.sub(r"\[concept_(?:spec_)?(\w+)\]", lambda m: m.group(1).replace('_', ' ').title(), s)
    s = re.sub(r"\[GetPlayer[^\]]*\]", "{n}", s)
    s = re.sub(r"#\w+ ", "", s).replace("#!", "")
    s = re.sub(r"\$(\w+)\$", r"{\1}", s)
    return s.replace("\\n", " / ").strip()

out = []
for k, old in b.items():
    new = r[k]
    if new == old:
        continue
    out.append(f"**{k.replace('notification_spec_', '')}**\n- Before: {plain(old)}\n- After: {plain(new)}\n")
kept = [k.replace('notification_spec_', '') for k in b if r[k] == b[k]]
out.append("**Kept as is:** " + ", ".join(kept))
open(sys.argv[3], 'w', encoding='utf-8').write("\n".join(out))
print(len(out) - 1, "changed,", len(kept), "kept")
