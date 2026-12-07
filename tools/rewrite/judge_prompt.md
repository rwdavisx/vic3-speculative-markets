Read-only. Do not edit, create or delete any file.

You are judging English text for a Victoria 3 mod. Read pairs.md in the current folder. Each pair is one game string written two ways, A and B, with a note on where it shows. For style, ../../vanilla_reference.md has samples of Victoria 3's own English.

For each pair pick the version a player would find clearer and more natural, and closer to how Victoria 3's own text reads. Judge meaning first: if one version is wrong, vague (an unclear "it"), or ungrammatical, the other wins. Then judge naturalness: plain, concrete words the game itself uses beat fancy or unusual ones. Answer "same" when neither is clearly better. Do not prefer a version just because it is longer or shorter.

Output only JSON, no prose, shaped like:
{"<key>": {"pick": "A" | "B" | "same", "why": "<at most 12 words>"}, ...}
covering every key in pairs.md.
