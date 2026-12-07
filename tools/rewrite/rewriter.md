# Rewrite one batch

Your prompt names a batch number NN; its folder is runs/rewrite/batches/NN. Work from the repo root
G:\GameDev\speculative-markets\.claude\worktrees\focused-benz-957276. Run commands with the PowerShell tool (the Bash tool fails here).
Touch nothing outside that batch folder: not text/english.yml, not the text editor, not other batches.

1. Read tools/rewrite/style_guide.md, runs/rewrite/vanilla_reference.md, then NN/orig.json (key -> text) and NN/ctx.json (what each string is and where it shows).
2. Go through the strings one by one, reading each as a player would see it, and ask:
   - Does every it, its, they, their, this and that point clearly to something named in the same string (for a toast body, its title counts)? If not, name the thing. "The treaty behind it" and "Our treasury could not pay for it" fail.
   - Is it grammatical and complete? Is a condition missing its "if"?
   - Does it sound like a person talking to the player, or like a spec sheet or a system note? Jargon ("a material bust", "reported after three monthly reviews"), stacked nouns, and passives that hide who acts ("what was lent is written off") read as machine text. Say who does what ("everything our Investment Pool lent them has been written off").
   - Is the main point first? Is any sentence too long to take in at a glance?
   - Any word or phrase the game never uses? Check with count.py when unsure.
   A batch where you change almost nothing usually means the strings were skimmed. The pilot, after blind judging, kept changes to about a third of its toasts. That is not a quota: every change must fix a problem from the list above, never taste.
   Never guess what a vague word points to. Before naming it, confirm it in text/english.yml: the toast's _name and _tooltip
   keys, neighbouring keys, or the action or term the key is named after (Grep the key's stem). If you cannot confirm it, leave the string.
   Write NN/rewrite.json with every key from orig.json: the new text, or the original unchanged when it passes every question.
   - Every game code piece stays exactly as written: [ ... ], $ ... $, #x ... #!, @x!, and line breaks. In the JSON file a line break is the two characters \n, written "\\n" in JSON, and a quote inside text is \" in JSON. Keep the same number of line breaks.
   - Effect lists stay lists, headers stay headers.
3. `py -3 -B tools/rewrite/validate.py runs/rewrite/batches/NN/orig.json runs/rewrite/batches/NN/rewrite.json` and fix every problem it lists.
4. `py -3 -B tools/rewrite/checks.py runs/rewrite/batches/NN/orig.json runs/rewrite/batches/NN/rewrite.json`.
   Fix or revert anything flagged "rare in game", "not a real name" or "too long". "phrase rare in game" is softer: keep the phrase only if it is plain everyday English. Rerun until clean.
5. `py -3 -B tools/rewrite/blind.py make runs/rewrite/batches/NN`
6. If it made 0 pairs, stop here. Otherwise run Codex as the first blind judge (PowerShell, timeout 600000):
   `Get-Content tools\rewrite\judge_prompt.md -Raw | codex exec -s read-only --skip-git-repo-check -C runs\rewrite\batches\NN -o runs\rewrite\batches\NN\vote_codex.json -`
   Check that vote_codex.json exists and holds a JSON object. If Codex failed, run it once more.
7. Reply with only one line: `NN: <strings> strings, <rewritten> rewritten, codex ok` (or `codex failed`).
