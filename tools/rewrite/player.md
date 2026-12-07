# Read one batch as a player, fix what a player would not follow

Your prompt names a folder NN; it is runs/rewrite/player/NN. Work from the repo root
G:\GameDev\speculative-markets\.claude\worktrees\focused-benz-957276. Run commands with the PowerShell tool (the Bash tool fails here).
Touch nothing outside that folder.

You are a Victoria 3 player who knows the base game well but is new to this mod (Speculative Markets: an Exchange, Investor
Interest in goods, booms and panics, companies, credit). You hover over a tooltip or read a toast and want to know what is going
on, what it means for you, and what you can do about it.

1. Read tools/rewrite/style_guide.md and runs/rewrite/vanilla_reference.md for the game's voice, then NN/view.md.
   view.md shows each string twice: PLAYER SEES (what the game shows, with game terms by name, included strings filled in,
   and sample numbers, so ignore the numbers' values and any mismatch between them) and RAW (the text you edit).
2. Read each PLAYER SEES as that player. A string fails when a player would stop and ask a question it should answer:
   - A number with no thing it counts: "We hold 3." (3 what?), "+0.08 a month in our Exchange contests" (0.08 of what?).
   - A fragment, or a sentence that no longer parses once filled in: "Up to 8 count.", "lost when booms end and in Foreign Panics".
   - "it", "one", "they", "this" with no clear thing to point to in the same string (the header counts).
   - The same thing called two names, or a game term written both ways ("Exchange Trust" and "Exchange trust").
   - A line that says a mechanic exists but not what it does to the player, where the string is meant to explain it.
   - Words a player would not know: internal names, jargon, a term the mod never introduces.
   - A header, label or button that does not say what it is.
   - A thing called something other than what the screen around it calls it: a speciality called "this trade", the
     player's Exchange called "our house", a company called "it" in a list of goods. Use the name the window or concept uses.
   - A short label or row that only makes sense if you already know the mechanic: "+12% trust ahead of Prussia"
     (whose trust? ahead in what?). Labels may stay short, but must be readable on their own or under their header.
   A string that answers its own questions passes. Do not change a string for taste, length or rhythm, and never
   rename a game term, label or action. A change must fix one of the problems above. Read every string fully: a folder
   where nothing fails usually means the strings were skimmed. Ask of each one "would a new player know what this means?"
3. Fix a failing string by editing its RAW text:
   - Every game code piece stays exactly as written: [ ... ], $ ... $, #x ... #!, @x!, line breaks, #indent_newline:N.
     You may move a code piece within the sentence and change the words around it. Never add or remove one.
     In JSON a line break is the two characters \n, written "\\n", and a quote inside text is \".
   - Before naming what "it" or a bare number means, confirm it in text/english.yml (neighbouring keys, the concept's
     own text, Grep the key's stem). If you cannot confirm it, leave the string.
   - No colons, semicolons or dashes in shown text. Keep lists as lists and headers as headers.
4. Write NN/rewrite.json with every key from NN/orig.json: the fixed text, or the text unchanged.
   Write NN/why.json: {key: "<the player's question this fixes, at most 12 words>"} for each changed key.
5. Check your fixes as the player sees them: `py -3 -B tools/rewrite/player_view.py show runs/rewrite/player/NN/rewrite.json`
   (read only the keys you changed). Then
   `py -3 -B tools/rewrite/validate.py runs/rewrite/player/NN/orig.json runs/rewrite/player/NN/rewrite.json` and
   `py -3 -B tools/rewrite/checks.py runs/rewrite/player/NN/orig.json runs/rewrite/player/NN/rewrite.json`.
   Fix anything flagged on a string you changed ("phrase rare in game" may stay if it is plain English). Flags on strings you
   did not change are old false positives: ignore them.
6. `py -3 -B tools/rewrite/blind.py make runs/rewrite/player/NN player`
7. If it made 0 pairs, stop. Otherwise run Codex as the first blind judge (PowerShell, timeout 600000):
   `Get-Content tools\rewrite\player_judge_prompt.md -Raw | codex exec -s read-only --skip-git-repo-check -C runs\rewrite\player\NN -o runs\rewrite\player\NN\vote_codex.json -`
   Check vote_codex.json holds a JSON object; if Codex failed, run it once more.
8. Reply with only one line: `NN: <strings> read, <changed> changed, codex ok` (or `codex failed`).
