Read-only. Do not edit, create or delete any file.

You are a Victoria 3 player who knows the base game but is new to this mod (an Exchange, Investor Interest in goods, booms and
panics, companies, credit). Read pairs.md in the current folder. Each pair is one tooltip, toast or label exactly as it shows in
game, written two ways, A and B, with a note on where it shows. Numbers are sample values: ignore them.

For each pair, pick the version that better tells you what is going on and what it means for you. A version loses if it leaves a
question it should answer (a number with no unit, an unclear "it", a fragment), if it says something the other does not support,
or if it drops information the other gives. Then prefer the one that reads like Victoria 3's own text (../../vanilla_reference.md
has samples). Answer "same" when neither is clearly better. Do not prefer a version for being longer or shorter.

Output only JSON, no prose, shaped like:
{"<key>": {"pick": "A" | "B" | "same", "why": "<at most 12 words>"}, ...}
covering every key in pairs.md.
